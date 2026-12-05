import { PerplexSession, recheck, checkPageOnChain } from '/sdk/perplex-sdk.js';

const $ = (id) => document.getElementById(id);
const getJ = async (p) => { const r = await fetch(p); const j = await r.json(); if (j.error) throw new Error(j.error); return j; };
const hhmmss = (t) => new Date(t).toLocaleTimeString('ro-RO', { hour12: false });
const short = (h) => (h ? `${h.slice(0, 8)}…${h.slice(-4)}` : '');
const ST = { human: 'om', no_muscle: 'fără mușchi', injected: 'injectat', site_only: 'doar în browser' };
const KIND = { move: 'mișcare', btn_down: 'click ↓', btn_up: 'click ↑', key_down: 'tastă ↓', key_up: 'tastă ↑', wheel: 'scroll' };
const REASONS = {
  no_band_linked: 'nicio brățară legată', no_signed_pages: 'nicio pagină semnată', no_input: 'niciun input',
  low_human_ratio: 'prea puține inputuri legate de un mușchi', unbound_input: 'inputuri fără mușchi (injectate sau doar în browser)',
  rejected_pages: 'pagini respinse', no_band: 'fără brățară', no_match: 'brățara nu a văzut inputul',
};

let cfg = { chains: [] };
let sel = null;     // selected exam id
let live = null;    // PerplexSession (watch)
let S = null;       // live state for the selected exam

async function init() {
  cfg = await getJ('/api/config');
  $('chains').innerHTML = cfg.chains.length
    ? cfg.chains.map((c) => `<div><b>${c.network}</b> (chain ${c.chain_id})<br><span class="mono">${short(c.attestation_registry)}</span>${c.explorer ? ` · <a target="_blank" href="${c.explorer}/address/${c.attestation_registry}">explorer</a>` : ''}</div>`).join('')
    : 'niciun chain configurat';
  refreshList();
  setInterval(refreshList, 2000);
  setInterval(renderStrip, 500);
}

async function refreshList() {
  const list = await getJ('/api/teacher/exams');
  if (!list.length) return;
  $('list').innerHTML = list.map((e) => `<div class="it ${e.id === sel ? 'sel' : ''}" data-id="${e.id}">
      <b>${esc(e.name)}</b> <span class="dim" style="float:right">${hhmmss(e.started_at)}</span><br>
      <span class="dim" style="font-size:.85rem">${e.finished_at ? (e.pass ? '<span class="g">✓ om</span>' : '<span class="r">✗ neconfirmat</span>') + ` · nota ${e.grade}` : '<span class="b">● în desfășurare</span>'}</span></div>`).join('');
  for (const el of document.querySelectorAll('.it')) el.onclick = () => select(el.dataset.id);
  if (!sel) select(list[0].id);
}

const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

async function select(id) {
  if (sel === id) return;
  sel = id;
  live?.stop();
  const e = await getJ(`/api/teacher/exams/${id}`);
  S = { exam: e, state: null, items: [], pages: [], anchors: new Map(), flags: [], result: null };
  $('main').classList.remove('hidden');
  $('m-name').textContent = e.name;
  $('m-ids').textContent = `sesiune ${e.id}${e.device_id ? ' · brățara ' + short(e.device_id) : ''}`;
  for (const k of ['items', 'pages']) $(k).innerHTML = '';
  $('verdict').classList.add('hidden'); $('re').classList.add('hidden');
  $('anchors').textContent = 'încă nimic: paginile se ancorează periodic (la ~1 min pe Cloudflare, ~30 s offline) și la finalul examenului';
  $('flags').textContent = 'niciuna';
  live = new PerplexSession({ verifierUrl: e.verifier_url, sessionId: e.id, clientToken: e.watch_token, watch: true, onMessage }).start();
  if (e.verdict) showVerdict({ ...e.verdict.claims, verified: e.verdict.verified });
  refreshList();
}

function onMessage(m) {
  if (m.type === 'snapshot') {
    S.items = m.items; S.pages = m.pages; S.flags = m.flags;
    for (const a of m.anchors) S.anchors.set(a.batch_id, a);
    setState(m.state); renderItems(); renderPages(); renderAnchors(); renderFlags();
    if (m.result) showVerdict({ ...m.result.claims });
  } else if (m.type === 'state') setState(m);
  else if (m.type === 'items') { S.items.push(...m.items); renderItems(); }
  else if (m.type === 'page') { S.pages.push(m); renderPages(); }
  else if (m.type === 'anchor') { S.anchors.set(m.batch_id, m); for (const p of S.pages) if (p.seq >= m.session_pages.from_seq && p.seq <= m.session_pages.to_seq) p.batch_id = m.batch_id; renderAnchors(); renderPages(); }
  else if (m.type === 'flag') { S.flags.push(m); renderFlags(); }
  else if (m.type === 'linked') { S.exam.device_id = m.device_id; $('m-ids').textContent = `sesiune ${S.exam.id} · brățara ${short(m.device_id)}`; }
  else if (m.type === 'finished') { showVerdict(m.claims); refreshList(); }
}

function setState(s) {
  S.state = s;
  if (s.device_id && S.exam.device_id !== s.device_id) { S.exam.device_id = s.device_id; $('m-ids').textContent = `sesiune ${S.exam.id} · brățara ${short(s.device_id)}`; }
  const h = s.human_live;
  $('t-human').innerHTML = h == null ? '<span class="dim">—</span>' : `<span class="${h >= 0.9 ? 'g' : h >= 0.6 ? 'a' : 'r'}">${Math.round(h * 100)}%</span>`;
  $('t-bound').textContent = s.summary.total ? `${s.summary.human}/${s.summary.total}` : '—';
  $('t-band').innerHTML = !s.device_id ? '<span class="r">lipsă</span>' : s.band_online ? '<span class="g">online</span>' : '<span class="a">tăcută</span>';
  $('t-pages').textContent = s.pages;
  $('t-score').innerHTML = s.page_human == null || !S.pages.at(-1)?.n_ev ? '—' : `${s.page_human}<span class="dim" style="font-size:.9rem"> ${s.model ?? ''}</span>`;
  const st = { live: ['b', '● live'], link_required: ['a', 'așteaptă brățara'], finishing: ['b', 'se sigilează…'], finished: ['dim', 'terminat'] }[s.status] ?? ['dim', s.status];
  $('m-status').innerHTML = `<span class="${st[0]}">${st[1]}</span>`;
}

function renderStrip() {
  if (!S) return;
  const now = S.state?.server_time ? Date.now() : Date.now();
  const from = now - 60_000;
  $('strip').innerHTML = S.items.filter((i) => i.t >= from).slice(-600).map((i) =>
    `<div class="tick ${i.group} b-${i.status}" title="${KIND[i.kind] ?? i.kind}: ${ST[i.status]}" style="left:${((i.t - from) / 60_000) * 100}%"></div>`).join('');
}

function renderItems() {
  const rows = S.items.filter((i) => i.group !== 'move' || i.status !== 'human').slice(-80).reverse();
  $('items').innerHTML = rows.map((i) => `<tr><td class="mono">${hhmmss(i.t)}</td><td>${KIND[i.kind] ?? i.kind}${i.n > 1 ? ` ×${i.n}` : ''}</td><td class="${i.status}">${ST[i.status]}${i.reason ? ` <span class="dim">(${REASONS[i.reason] ?? i.reason})</span>` : ''}</td></tr>`).join('');
}

function renderPages() {
  $('pages').innerHTML = S.pages.slice(-60).reverse().map((p) => `<tr>
    <td class="mono">${p.seq}</td><td class="mono">${hhmmss(p.t0u)}</td>
    <td class="${!p.n_ev ? 'dim' : p.human >= 90 ? 'g' : p.human >= 60 ? 'a' : 'r'}">${p.n_ev ? p.human : '—'}</td>
    <td class="mono">${p.n_ev} / ${p.n_bound} / ${p.n_inj}</td>
    <td class="mono dim" title="${p.digest}">${short(p.digest)}</td>
    <td>${p.chain === 'gap' ? '<span class="a">gol</span>' : '<span class="g">✓</span>'}</td>
    <td>${p.batch_id ? `<span class="g">#${p.batch_id}</span>` : '<span class="dim">…</span>'}</td>
    <td>${p.batch_id ? `<button class="small ghost" data-seq="${p.seq}">verifică pe chain</button>` : ''}</td></tr>`).join('');
  for (const b of document.querySelectorAll('#pages button')) b.onclick = () => verifyOnChain(Number(b.dataset.seq), b);
}

async function verifyOnChain(seq, btn) {
  btn.disabled = true; btn.textContent = '…';
  try {
    const p = await getJ(`${S.exam.verifier_url}/v1/pages/${S.exam.device_id}/${seq}/proof`);
    const out = [];
    for (const a of p.anchors.filter((x) => x.status === 'final')) {
      const chain = cfg.chains.find((c) => c.network === a.network);
      // straight to the chain's RPC: our server is not involved in this answer
      const r = await checkPageOnChain({ rpc: chain?.rpc ?? a.rpc, contract: a.contract, core: p.core, sig: p.sig, proof: p.proof, rootId: a.root_id });
      out.push(`${a.network}: ${r.name}`);
    }
    btn.outerHTML = out.length ? `<span class="${out.every((x) => x.endsWith('Ok')) ? 'g' : 'r'}" title="eth_call AttestationRegistry.checkPage, direct din browser">${out.join(', ')} ✓</span>` : '<span class="a">ancora nu e finală</span>';
  } catch (e) { btn.textContent = 'eroare'; btn.title = e.message; }
}

function renderAnchors() {
  const list = [...S.anchors.values()].sort((a, b) => a.batch_id - b.batch_id);
  if (!list.length) return;
  $('anchors').innerHTML = `<table><thead><tr><th>lot</th><th>pagini</th><th>rădăcina Merkle</th><th>chain</th><th>root id</th><th>tranzacție</th></tr></thead><tbody>${
    list.flatMap((a) => a.chains.map((c) => `<tr><td>#${a.batch_id}</td><td class="mono">${a.session_pages.from_seq}–${a.session_pages.to_seq}</td>
      <td class="mono" title="${a.root}">${short(a.root)}</td><td>${c.network}</td><td>${c.root_id ?? '…'}</td>
      <td>${c.tx ? (c.explorer ? `<a target="_blank" href="${c.explorer}">${short(c.tx)}</a>` : `<span class="mono">${short(c.tx)}</span>`) : ''} <span class="${c.status === 'final' ? 'g' : c.status === 'error' ? 'r' : 'a'}">${c.status}</span></td></tr>`)).join('')}</tbody></table>`;
}

function renderFlags() {
  if (!S.flags.length) return;
  $('flags').innerHTML = S.flags.slice(-30).reverse().map((f) => `<div><span class="mono dim">${hhmmss(f.t)}</span> <span class="r">${f.kind}</span> ${f.reason} <span class="mono dim">${esc(JSON.stringify(f.detail ?? {}))}</span></div>`).join('');
}

function showVerdict(c) {
  $('verdict').classList.remove('hidden');
  const reasons = (c.reasons ?? []).map((r) => REASONS[r] ?? r).join('; ');
  $('v-body').innerHTML = `<div class="result-big">${c.pass ? '<span class="g">✓ Om confirmat</span>' : '<span class="r">✗ Neconfirmat</span>'}</div>
    ${reasons ? `<p class="dim">Motiv: ${reasons}</p>` : ''}
    <div class="kv"><div>Inputuri legate de mușchi</div><div>${c.summary.n_bound} / ${c.summary.n_ev} (${Math.round(c.summary.human_ratio * 100)}%)</div>
    <div>Injectate · doar în browser · fără mușchi</div><div>${c.summary.n_inj} · ${c.summary.n_site_only} · ${c.summary.n_no_muscle}</div>
    <div>Pagini</div><div>${c.pages.count} (seq ${c.pages.from_seq}–${c.pages.to_seq}), capul lanțului <span class="mono">${short(c.pages.head)}</span></div>
    <div>Rezultat pe chain</div><div>${(c.session_anchor?.chains ?? []).map((x) => `${x.network}: ${x.explorer ? `<a target="_blank" href="${x.explorer}">${x.status}</a>` : `${x.status} <span class="mono dim">${short(x.tx)}</span>`}`).join(', ') || '—'}</div>
    <div>Token (JWS ES256)</div><div>${c.verified === false ? '<span class="r">semnătură invalidă</span>' : '<span class="g">verificat de platformă cu JWKS ✓</span>'}</div></div>
    <details style="margin-top:10px"><summary class="dim">conținutul tokenului</summary><pre>${esc(JSON.stringify(c, null, 2))}</pre></details>`;
}

$('recheck').onclick = async () => {
  $('re').classList.remove('hidden');
  $('re-body').textContent = 'Descarc dovezile și verific totul aici, în browser…';
  try {
    const { evidence, site_log } = await getJ(`/api/teacher/exams/${sel}/evidence`);
    if (!site_log.length) { $('re-body').innerHTML = '<span class="a">Jurnalul paginii se trimite la final: trimite examenul, apoi re-verifică.</span>'; return; }
    const chain = cfg.chains[0];
    const r = await recheck(evidence, site_log, chain ? { rpc: chain.rpc, device_registry: chain.device_registry } : null);
    const okPages = r.pages.filter((p) => p.signature && p.digest && p.chain !== 'BROKEN' && p.events !== false).length;
    $('re-body').innerHTML = `<div class="kv">
      <div>Brățara</div><div>${r.device ? `${short(r.device.id)} · id = keccak(cheie) ${r.device.id_matches_key ? '<span class="g">✓</span>' : '<span class="r">✗</span>'} · pe chain: ${r.device.on_chain ?? '—'}` : '<span class="r">lipsă</span>'}</div>
      <div>Pagini</div><div>${okPages} / ${r.pages.length} cu semnătură P-256, hash, lanț și listă de evenimente corecte</div>
      <div>Inputuri (recalculat aici)</div><div>${r.summary.human} / ${r.summary.total} legate de mușchi (${Math.round(r.summary.human_ratio * 100)}%)</div>
      <div>Concordă cu verificatorul</div><div>${r.agrees_with_server === undefined ? '—' : r.agrees_with_server ? '<span class="g">da ✓</span>' : '<span class="r">NU</span>'}</div>
      <div>Probleme</div><div>${r.problems.length ? `<span class="r">${esc(r.problems.join('; '))}</span>` : '<span class="g">niciuna</span>'}</div></div>`;
  } catch (e) { $('re-body').innerHTML = `<span class="r">${esc(e.message)}</span>`; }
};

init();
