import { PerplexSession, recheck, checkPageOnChain, decodeCore } from '/sdk/perplex-sdk.js';

const $ = (id) => document.getElementById(id);
const getJ = async (p) => { const r = await fetch(p); const j = await r.json(); if (j.error) throw new Error(j.error); return j; };
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const hms = (t) => new Date(t).toLocaleTimeString('ro-RO', { hour12: false });
const hmsms = (t) => `${hms(t)}.${String(Math.floor(((t % 1000) + 1000) % 1000)).padStart(3, '0')}`;
const short = (h) => (h ? `${h.slice(0, 6)}…${h.slice(-4)}` : '');
const pct = (x) => `${Math.round(x * 100)}%`;
const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;
const NET = { 'base-sepolia': 'Base Sepolia', sepolia: 'Ethereum Sepolia', local: 'lanțul local' };
const net = (n) => NET[n] ?? n;

// Four outcomes for one input. Color always comes with a label.
const CATS = ['human', 'muscle', 'program', 'none'];
const CAT = {
  human: { label: 'Om', cls: 'human' },
  muscle: { label: 'Fără mușchi', cls: 'warn' },
  program: { label: 'Generat de program', cls: 'bot' },
  none: { label: 'Fără brățară', cls: 'none' },
};
const catOf = (i) => (i.status === 'human' ? 'human' : i.status === 'no_muscle' ? 'muscle' : i.status === 'injected' ? 'program' : i.reason === 'no_band' ? 'none' : 'program');
const why = (i) => ({
  no_muscle: 'Brățara a văzut inputul, dar mușchiul nu s-a mișcat.',
  injected: 'Injectat în Windows de un program, nu de mouse sau tastatură.',
  site_only: i.reason === 'no_band' ? 'Brățara nu transmitea atunci, deci nimic nu îl dovedește.' : 'Doar browserul l-a văzut: l-a generat un program din interiorul browserului.',
}[i.status] ?? '');
const KIND = { move: 'Mișcare de mouse', btn_down: 'Click', btn_up: 'Click (eliberare)', key_down: 'Tastă', key_up: 'Tastă (eliberare)', wheel: 'Scroll' };
const REASONS = {
  no_band_linked: 'nicio brățară legată', no_signed_pages: 'nicio pagină semnată', no_input: 'niciun input',
  low_human_ratio: 'prea puține inputuri cu mușchi', unbound_input: 'prea multe inputuri generate de un program',
  rejected_pages: 'pagini respinse',
};
const FLAGS = { page_rejected: 'Pagină respinsă', page_gap: 'Lipsesc pagini din lanț', pages_missing: 'Lipsesc pagini din lanț' };

const css = getComputedStyle(document.documentElement);
const V = (n) => css.getPropertyValue(n).trim();
const COL = { human: V('--human'), muscle: V('--warn'), program: V('--bot'), none: V('--none'), ink: V('--ink'), muted: V('--muted'), line: V('--line'), line2: V('--line-2'), wash: '#f4f4f2' };

let cfg = { chains: [] };
let sel = null;    // selected exam id
let live = null;   // watch socket for the selected exam
let S = null;      // everything known about the selected exam
let win = 60;      // timeline window: 60 s or 'all'
let listSig = '';
let hover = null;  // item under the pointer on the timeline

// ------------------------------------------------------------------ list of exams

async function init() {
  try { cfg = await getJ('/api/config'); } catch { /* exam backend down: the list call below shows it */ }
  $('chains').innerHTML = cfg.chains.length
    ? cfg.chains.map((c) => `<div><b>${esc(net(c.network))}</b><br>${c.explorer
      ? `<a href="${esc(c.explorer)}/address/${esc(c.attestation_registry)}" target="_blank" rel="noopener">AttestationRegistry ↗</a><br><a href="${esc(c.explorer)}/address/${esc(c.device_registry)}" target="_blank" rel="noopener">DeviceRegistry ↗</a>`
      : `<span class="mono">${short(c.attestation_registry)}</span>`}</div>`).join('')
    : 'Niciun blockchain configurat.';
  await refreshList();
  setInterval(refreshList, 2000);
  setInterval(draw, 200);
  new ResizeObserver(() => draw()).observe($('tl-wrap'));
}

function itemState(e) {
  if (!e.finished_at) return '<span class="dot human pulse"></span>live';
  const r = e.human_ratio == null ? '' : pct(e.human_ratio);
  return e.pass ? `<span class="dot human"></span>${r}` : `<span class="dot bot"></span>${r || 'neconfirmat'}`;
}

function when(t) {
  const d = new Date(t), today = new Date().toDateString() === d.toDateString();
  return (today ? '' : d.toLocaleDateString('ro-RO', { day: '2-digit', month: '2-digit' }) + ' ') + d.toLocaleTimeString('ro-RO', { hour: '2-digit', minute: '2-digit' });
}

async function refreshList() {
  let list;
  try { list = await getJ('/api/teacher/exams'); } catch { return; }
  const sig = JSON.stringify(list) + '|' + sel;
  if (sig === listSig) return; // rebuild only on change, so keyboard focus is kept
  listSig = sig;
  $('count').textContent = list.length ? String(list.length) : '';
  if (!list.length) return;
  $('list').innerHTML = list.map((e) => `<button class="it" type="button" data-id="${esc(e.id)}" aria-current="${e.id === sel}">
      <span class="it-name">${esc(e.name)}</span><span class="it-state">${itemState(e)}</span><span class="it-time">${when(e.started_at)}</span></button>`).join('');
  for (const b of $('list').querySelectorAll('.it')) b.onclick = () => select(b.dataset.id);
  if (!sel) select(list[0].id);
}

async function select(id) {
  if (sel === id) return;
  sel = id;
  listSig = '';
  for (const b of $('list').querySelectorAll('.it')) b.setAttribute('aria-current', String(b.dataset.id === id));
  live?.stop();
  live = null;
  let e;
  try { e = await getJ(`/api/teacher/exams/${encodeURIComponent(id)}`); } catch { return; }
  if (sel !== id) return;
  S = { exam: e, state: null, items: [], pages: [], anchors: new Map(), flags: [], result: null, checks: new Map(), source: 'live' };
  hover = null;
  $('placeholder').hidden = true;
  $('detail').hidden = false;
  $('re').hidden = true;
  if (e.verdict) S.result = { claims: e.verdict.claims, token: e.verdict.token, verified: e.verdict.verified };
  renderAll();
  live = new PerplexSession({ verifierUrl: e.verifier_url, sessionId: e.id, clientToken: e.watch_token, watch: true,
    onMessage: (m) => { if (S?.exam.id === id) onMessage(m); } }).start();
}

// ------------------------------------------------------------------ live messages from the verifier

function onMessage(m) {
  switch (m.type) {
    case 'snapshot':
      S.items = m.items; S.pages = m.pages; S.flags = m.flags;
      for (const a of m.anchors) S.anchors.set(a.batch_id, a);
      S.state = m.state;
      if (m.result) S.result = { ...S.result, claims: m.result.claims, token: m.result.token };
      renderAll();
      // the verifier keeps per-input detail in memory only while the exam runs; afterwards rebuild it from the evidence
      if (finished() && (!m.items.length || !m.pages.length)) hydrate(S.exam.id);
      break;
    case 'state': S.state = m; if (m.device_id) S.exam.device_id = m.device_id; renderHead(); renderHero(); renderTiles(); break;
    case 'items': S.items.push(...m.items); renderHero(); renderBad(); break;
    case 'page': S.pages.push(m); renderPages(); renderTiles(); break;
    case 'anchor':
      S.anchors.set(m.batch_id, m);
      for (const p of S.pages) if (p.seq >= m.session_pages.from_seq && p.seq <= m.session_pages.to_seq) p.batch_id = m.batch_id;
      renderAnchors(); renderPages(); renderTiles();
      break;
    case 'flag': S.flags.push(m); renderFlags(); break;
    case 'linked': S.exam.device_id = m.device_id; renderHead(); renderTiles(); break;
    case 'finished': {
      S.result = { ...S.result, claims: m.claims, token: m.token };
      renderAll();
      listSig = '';
      const id = S.exam.id;
      // the grade is written by the exam backend right after the verifier answers
      setTimeout(async () => { try { const e = await getJ(`/api/teacher/exams/${encodeURIComponent(id)}`); if (S?.exam.id === id) { S.exam.grade = e.grade; S.result.verified = e.verdict?.verified; renderHead(); renderToken(); } } catch { /* later */ } }, 2500);
      break;
    }
  }
}

const finished = () => !!S.result || S.state?.status === 'finished';

const slim = (i) => ({ t: Math.round(i.t), kind: i.kind, group: i.group, status: i.status, reason: i.reason, n: i.n, dt: i.dt });
const GROUP_KIND = { click: 'btn_down', key: 'key_down', move: 'move', wheel: 'wheel' };

async function hydrate(id) {
  let ev;
  try { ev = await getJ(`/api/teacher/exams/${encodeURIComponent(id)}/evidence`); } catch { return; }
  if (S?.exam.id !== id) return;
  const { evidence, site_log } = ev;
  if (!S.pages.length) {
    let prev = null;
    S.pages = evidence.pages.map((p) => {
      const c = decodeCore(p.core);
      const out = { seq: c.seq, t0u: c.t0 + c.utc_off, t1u: c.t1 + c.utc_off, human: c.human, n_ev: c.n_ev, n_bound: c.n_bound, n_inj: c.n_inj,
        digest: p.digest, batch_id: p.batch_id, chain: prev === null || prev + 1 === c.seq ? 'ok' : 'gap' };
      prev = c.seq;
      return out;
    });
  }
  if (!S.items.length) {
    if (site_log.length && evidence.pages.some((p) => p.events)) {
      // the same cross-check the verifier ran, redone here from the band's signed lists and the page's own log
      const r = await recheck(evidence, site_log, null);
      S.items = r.items.map(slim);
      S.source = 'recheck';
    } else if (S.result?.claims?.summary?.unbound?.length || S.result?.claims) {
      // older than an hour: the event lists are gone, the signed result still lists the inputs without a muscle
      S.items = (S.result.claims.summary.unbound ?? []).map((u) => {
        const status = ['no_match', 'no_band', 'site_only'].includes(u.reason) ? 'site_only' : u.reason;
        return { t: u.t, kind: GROUP_KIND[u.kind] ?? u.kind, group: u.kind, status, reason: status === 'site_only' ? u.reason : undefined };
      });
      S.source = 'claims';
    }
  }
  if (S?.exam.id === id) renderAll();
}

function renderAll() { renderHead(); renderHero(); renderTiles(); renderBad(); renderPages(); renderAnchors(); renderFlags(); renderToken(); draw(); }

function renderHead() {
  const e = S.exam;
  $('m-name').textContent = e.name;
  const bits = [`început la ${hms(e.started_at)}`];
  if (e.device_id) bits.push(`brățara <span class="mono">${short(e.device_id)}</span>`);
  if (e.grade != null) bits.push(`nota ${String(e.grade).replace('.', ',')}`);
  $('m-meta').innerHTML = bits.join('<span aria-hidden="true"> · </span>');
  const st = S.state?.status;
  $('m-status').innerHTML = finished() ? '<span class="dot none"></span>Terminat'
    : st === 'finishing' ? '<span class="dot warn pulse"></span>Se sigilează'
    : st === 'link_required' ? '<span class="dot warn"></span>Așteaptă brățara'
    : '<span class="dot human pulse"></span>În desfășurare';
}

function counts() {
  if (S.source === 'claims') {
    const s = S.result.claims.summary, noBand = !S.result.claims.device;
    return { human: s.n_bound, muscle: s.n_no_muscle, program: s.n_inj + (noBand ? 0 : s.n_site_only), none: noBand ? s.n_site_only : 0 };
  }
  const k = { human: 0, muscle: 0, program: 0, none: 0 };
  for (const i of S.items) k[catOf(i)]++;
  return k;
}

function renderHero() {
  const k = counts(), total = CATS.reduce((a, c) => a + k[c], 0);
  $('h-pct').innerHTML = total ? `${Math.round((k.human / total) * 100)}<small>%</small>` : '<span class="nil">nicio dată încă</span>';
  $('seg').innerHTML = total ? CATS.filter((c) => k[c]).map((c) => `<i style="flex-grow:${k[c]};background:${COL[c]}"></i>`).join('') : '';
  $('seg').setAttribute('aria-label', CATS.map((c) => `${CAT[c].label}: ${k[c]}`).join(', '));
  $('legend').innerHTML = CATS.map((c) => `<li><span class="dot ${CAT[c].cls}"></span>${CAT[c].label} <b>${k[c]}</b></li>`).join('');
  const c = S.result?.claims;
  $('v-chip').innerHTML = !c ? (total ? '<span class="chip none">în desfășurare</span>' : '')
    : c.pass ? '<span class="chip human"><span class="dot human"></span>Om confirmat</span>'
    : `<span class="chip ${c.device ? 'bot' : 'none'}"><span class="dot ${c.device ? 'bot' : 'none'}"></span>Neconfirmat</span>`;
  const strict = (S.state?.policy ?? c?.policy) === 'strict';
  const rule = strict ? 'Trece cu cel puțin 90% inputuri cu mușchi și niciunul generat de un program.' : 'Trece cu cel puțin 80% inputuri cu mușchi și cel mult 2% generate de un program.';
  $('note').className = c && !c.pass ? 'note bad' : 'note';
  $('note').textContent = c && !c.pass && c.reasons?.length ? `Motiv: ${c.reasons.map((r) => REASONS[r] ?? r).join('; ')}. ${rule}` : rule;
}

function renderTiles() {
  const s = S.state, e = S.exam;
  const h = s?.human_live;
  if (finished()) { $('t-live').innerHTML = '—'; $('t-live-s').textContent = 'examenul s-a încheiat'; }
  else if (h == null) { $('t-live').innerHTML = '—'; $('t-live-s').textContent = 'niciun input în ultimele 10 s'; }
  else { $('t-live').innerHTML = `<span class="dot ${h >= 0.9 ? 'human' : h >= 0.6 ? 'warn' : 'bot'}"></span>${pct(h)}`; $('t-live-s').textContent = 'inputuri cu mușchi'; }

  const dev = s?.device_id ?? e.device_id;
  $('t-band').innerHTML = !dev ? '<span class="dot none"></span>Lipsă'
    : finished() ? '<span class="dot none"></span>Detașată'
    : s?.band_online ? '<span class="dot human pulse"></span>Transmite'
    : '<span class="dot warn"></span>Tăcută';
  $('t-band-s').textContent = dev ? short(dev) : 'nicio brățară legată';

  $('t-pages').textContent = String(S.pages.length);
  const gaps = S.pages.filter((p) => p.chain === 'gap').length;
  $('t-pages-s').innerHTML = gaps ? `<span class="t-warn">${plural(gaps, 'gol', 'goluri')} în lanț</span>` : 'una pe secundă, fiecare legată de cea dinainte';

  const anchors = [...S.anchors.values()];
  const final = anchors.filter((a) => a.chains.some((c) => c.status === 'final')).length;
  $('t-chain').textContent = anchors.length ? plural(final, 'lot', 'loturi') : '—';
  const rec = S.result?.claims?.session_anchor?.chains?.find((c) => c.status === 'final');
  const nets = [...new Set(anchors.flatMap((a) => a.chains.map((c) => net(c.network))))].join(', ') || net(cfg.chains[0]?.network ?? '') || '';
  $('t-chain-s').textContent = rec ? `rezultatul e scris pe ${net(rec.network)}` : anchors.length ? `confirmate pe ${nets}` : 'primul lot pleacă în cel mult un minut';
}

function renderBad() {
  const bad = S.items.filter((i) => i.status !== 'human');
  const total = CATS.reduce((a, c) => a + counts()[c], 0);
  $('bad-n').textContent = bad.length ? String(bad.length) : '';
  $('tl-note').textContent = !total ? '' : S.source === 'recheck' ? 'Examen încheiat: inputurile au fost recalculate aici, în browser, din paginile semnate de brățară și jurnalul paginii.'
    : S.source === 'claims' ? 'Detaliile fiecărui input se păstrează o oră. Acum se văd doar inputurile fără mușchi, din rezultatul semnat.' : '';
  if (!total) { $('bad').innerHTML = '<p class="empty-row">Încă niciun input judecat.</p>'; return; }
  if (!bad.length) {
    $('bad').innerHTML = `<div class="ok-state"><svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M4 9.5l3.2 3.2L14 5.8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>Toate cele ${total} inputuri au avut un mușchi în spate.</div>`;
    return;
  }
  $('bad').innerHTML = bad.slice(-150).reverse().map((i) => {
    const c = catOf(i);
    return `<div class="bad-row"><span class="dot ${CAT[c].cls}" title="${CAT[c].label}"></span><span><b>${KIND[i.kind] ?? i.kind}</b>${i.n > 1 ? ` <span class="muted">×${i.n}</span>` : ''}</span><span class="mono tm">${hms(i.t)}</span><span class="why">${why(i)}</span></div>`;
  }).join('');
}

function anchorFinal(p) { return !!p.batch_id && !!S.anchors.get(p.batch_id)?.chains.some((c) => c.status === 'final'); }

function checkCell(p) {
  const r = S.checks.get(p.seq);
  if (r) return r;
  if (!p.batch_id) return '';
  return anchorFinal(p) ? `<button class="btn btn-ghost btn-sm" type="button" data-seq="${p.seq}">Verifică pe blockchain</button>` : '<span class="muted">se confirmă</span>';
}

function renderPages() {
  $('pages-empty').hidden = S.pages.length > 0;
  $('pages').innerHTML = S.pages.slice(-120).reverse().map((p) => `<tr>
    <td class="mono">${p.seq}</td><td class="mono">${hms(p.t0u)}</td>
    <td>${p.n_ev ? `<span class="${p.human >= 90 ? 't-human' : p.human >= 60 ? 't-warn' : 't-bot'}">${p.human}</span>` : '<span class="muted">—</span>'}</td>
    <td class="mono">${p.n_ev}${p.n_inj ? ` <span class="t-bot">(${p.n_inj} inj.)</span>` : ''}</td>
    <td>${p.chain === 'gap' ? '<span class="t-warn">gol</span>' : '<span class="t-human" title="legată de pagina dinainte">✓</span>'}</td>
    <td>${p.batch_id ? `#${p.batch_id}` : '<span class="muted">în coadă</span>'}</td>
    <td>${checkCell(p)}</td></tr>`).join('');
  for (const b of $('pages').querySelectorAll('button[data-seq]')) b.onclick = () => verifyOnChain(Number(b.dataset.seq), b);
}

async function verifyOnChain(seq, btn) {
  btn.disabled = true;
  btn.textContent = 'Se verifică…';
  const id = S.exam.id;
  try {
    const p = await getJ(`${S.exam.verifier_url}/v1/pages/${S.exam.device_id}/${seq}/proof`);
    const out = [];
    for (const a of p.anchors.filter((x) => x.status === 'final')) {
      const chain = cfg.chains.find((c) => c.network === a.network);
      // straight to the chain's public RPC: our server is not part of this answer
      const r = await checkPageOnChain({ rpc: chain?.rpc ?? a.rpc, contract: a.contract, core: p.core, sig: p.sig, proof: p.proof, rootId: a.root_id });
      out.push({ network: a.network, name: r.name });
    }
    const ok = out.length && out.every((x) => x.name === 'Ok');
    const html = !out.length ? '<span class="muted">ancora nu e confirmată încă</span>'
      : `<span class="res ${ok ? 't-human' : 't-bot'}" title="AttestationRegistry.checkPage, apelat din browser direct la RPC-ul public al ${esc(out.map((x) => net(x.network)).join(', '))}"><span class="dot ${ok ? 'human' : 'bot'}"></span>${ok ? `Ok pe ${esc(out.map((x) => net(x.network)).join(', '))}` : esc(out.map((x) => `${net(x.network)}: ${x.name}`).join(', '))}</span>`;
    if (S?.exam.id === id) { S.checks.set(seq, html); renderPages(); }
  } catch (e) { btn.disabled = false; btn.textContent = 'Eroare, reîncearcă'; btn.title = e.message; }
}

const ST = (s) => (s === 'final' ? '<span class="t-human">confirmat</span>' : s === 'error' ? '<span class="t-bot">eroare, se reîncearcă</span>' : '<span class="t-warn">se trimite</span>');
const txLink = (c) => (c.tx ? (c.explorer ? `<a href="${esc(c.explorer)}" target="_blank" rel="noopener" class="mono">${short(c.tx)} ↗</a>` : `<span class="mono">${short(c.tx)}</span>`) : '<span class="muted">—</span>');

function renderAnchors() {
  const list = [...S.anchors.values()].sort((a, b) => a.batch_id - b.batch_id);
  const rec = S.result?.claims?.session_anchor;
  if (!list.length && !rec?.chains?.length) { $('anchors').innerHTML = '<p class="empty-row">Încă nimic ancorat.</p>'; return; }
  const rows = list.flatMap((a) => a.chains.map((c) => `<tr><td>Lot #${a.batch_id}</td><td class="mono">${a.session_pages.from_seq}–${a.session_pages.to_seq}</td>
    <td class="mono" title="${esc(a.root)}">${short(a.root)}</td><td>${esc(net(c.network))}</td><td>${txLink(c)}</td><td>${ST(c.status)}</td></tr>`));
  for (const c of rec?.chains ?? []) rows.push(`<tr><td><b>Rezultatul examenului</b></td><td class="muted">toate</td><td class="mono" title="${esc(rec.key)}">${short(rec.key)}</td><td>${esc(net(c.network))}</td><td>${txLink(c)}</td><td>${ST(c.status)}</td></tr>`);
  $('anchors').innerHTML = `<div class="scroll" style="max-height:300px"><table class="tbl"><thead><tr><th>Ce</th><th>Pagini</th><th title="rădăcina Merkle sau cheia sesiunii">Rădăcină</th><th>Rețea</th><th>Tranzacție</th><th>Stare</th></tr></thead><tbody>${rows.join('')}</tbody></table></div>`;
}

function renderFlags() {
  if (!S.flags.length) { $('flags').hidden = true; return; }
  $('flags').hidden = false;
  $('flags').innerHTML = `<b>${plural(S.flags.length, 'alertă', 'alerte')}</b><ul>${S.flags.slice(-8).reverse().map((f) =>
    `<li><span class="mono">${hms(f.t)}</span> ${esc(FLAGS[f.kind] ?? FLAGS[f.reason] ?? f.kind)}${f.detail?.seq != null ? ` (pagina ${esc(f.detail.seq)})` : ''}</li>`).join('')}</ul>`;
}

function renderToken() {
  const r = S.result;
  if (!r?.claims) { $('token').hidden = true; return; }
  $('token').hidden = false;
  const c = r.claims, s = c.summary;
  const rows = [
    ['Verdict', c.pass ? '<span class="t-human">om confirmat</span>' : `<span class="t-bot">neconfirmat</span>${c.reasons?.length ? ` <span class="muted">(${esc(c.reasons.map((x) => REASONS[x] ?? x).join('; '))})</span>` : ''}`],
    ['Inputuri', `${s.n_bound} din ${s.n_ev} cu mușchi (${pct(s.human_ratio)}) · ${s.n_inj} injectate · ${s.n_site_only} doar în browser · ${s.n_no_muscle} fără mușchi`],
    ['Pagini', `${c.pages.count}, de la #${c.pages.from_seq} la #${c.pages.to_seq}, ultima <span class="mono">${short(c.pages.head)}</span>`],
    ['Semnătura', r.verified === true ? '<span class="t-human">verificată de platformă cu cheia publică a verificatorului</span>' : r.verified === false ? '<span class="t-bot">invalidă</span>' : '<span class="muted">se verifică</span>'],
  ];
  $('token-body').innerHTML = `<dl class="kv">${rows.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join('')}</dl>
    <details class="raw"><summary>Conținutul tokenului</summary><pre>${esc(JSON.stringify(c, null, 2))}</pre></details>`;
}

// ------------------------------------------------------------------ timeline: what the PC received vs what the muscle did

for (const b of document.querySelectorAll('.seg-ctl button')) b.onclick = () => {
  win = b.dataset.win === 'all' ? 'all' : 60;
  for (const x of document.querySelectorAll('.seg-ctl button')) x.setAttribute('aria-pressed', String(x === b));
  draw();
};

function domain() {
  const last = S.items.reduce((m, i) => Math.max(m, i.t), 0);
  const end = finished() ? Math.max(last, S.exam.started_at) + 1500 : Math.max(Date.now(), last);
  if (win === 60) return [end - 60_000, end];
  const first = S.items.reduce((m, i) => Math.min(m, i.t), Infinity);
  const start = Math.min(S.exam.started_at, first) - 500;
  return [start, Math.max(end, start + 10_000)];
}

const G = { L: 104, R: 10, laneH: 58, gap: 20, top: 6 };

function layout(W) {
  const A = { y0: G.top, y1: G.top + G.laneH };
  const B = { y0: A.y1 + G.gap, y1: A.y1 + G.gap + G.laneH };
  return { A, B, axis: B.y1 + 8, plotW: W - G.L - G.R };
}

function draw() {
  if (!S || $('detail').hidden) return;
  const cv = $('tl'), wrap = $('tl-wrap');
  const W = wrap.clientWidth, H = wrap.clientHeight, dpr = window.devicePixelRatio || 1;
  if (!W) return;
  if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
  const g = cv.getContext('2d');
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, W, H);
  const { A, B, axis, plotW } = layout(W);
  const [t0, t1] = domain();
  const x = (t) => G.L + ((t - t0) / (t1 - t0)) * plotW;
  const font = (w, px) => `${w} ${px}px Geist, system-ui, sans-serif`;

  // lanes
  g.fillStyle = COL.wash;
  for (const l of [A, B]) { g.beginPath(); g.roundRect(G.L, l.y0, plotW, G.laneH, 8); g.fill(); }
  g.textBaseline = 'alphabetic';
  g.fillStyle = COL.ink; g.font = font(500, 13);
  g.fillText('Calculatorul', 0, (A.y0 + A.y1) / 2 - 1);
  g.fillText('Mușchiul', 0, (B.y0 + B.y1) / 2 - 1);
  g.fillStyle = COL.muted; g.font = font(400, 11.5);
  g.fillText('ce a primit', 0, (A.y0 + A.y1) / 2 + 14);
  g.fillText('semnat de brățară', 0, (B.y0 + B.y1) / 2 + 14);

  // time grid and axis
  const span = t1 - t0;
  const relative = win === 60 && !finished();
  const step = relative ? 10_000 : [1e3, 2e3, 5e3, 10e3, 15e3, 30e3, 60e3, 120e3, 300e3, 600e3, 900e3, 1800e3, 3600e3].find((s) => span / s <= 7) ?? 3600e3;
  g.font = font(400, 11); g.fillStyle = COL.muted; g.textBaseline = 'top';
  const ticks = [];
  if (relative) for (let k = 0; k <= 6; k++) ticks.push([t1 - k * 10_000, k === 0 ? 'acum' : `−${k * 10} s`]);
  else for (let t = Math.ceil(t0 / step) * step; t <= t1; t += step) ticks.push([t, step >= 60e3 ? new Date(t).toLocaleTimeString('ro-RO', { hour: '2-digit', minute: '2-digit' }) : hms(t)]);
  for (const [t, label] of ticks) {
    const xx = x(t);
    if (xx < G.L - 0.5 || xx > W - G.R + 0.5) continue;
    g.fillStyle = COL.line; g.fillRect(Math.round(xx), A.y0, 1, B.y1 - A.y0);
    g.fillStyle = COL.muted;
    const w = g.measureText(label).width;
    g.fillText(label, Math.min(Math.max(xx - w / 2, G.L), W - G.R - w), axis);
  }

  g.save();
  g.beginPath(); g.rect(G.L, 0, plotW, H); g.clip();

  // band coverage: one thin segment per signed page, in the page's clock
  const off = S.state?.offset_ms ?? 0;
  g.fillStyle = COL.line2;
  for (const p of S.pages) {
    const a = x(p.t0u - off), b = x(p.t1u - off);
    if (b < G.L || a > W) continue;
    g.beginPath(); g.roundRect(a + 0.5, B.y1 - 7, Math.max(1.5, b - a - 1), 3, 1.5); g.fill();
  }

  // inputs from the last 3.25 s are still being judged (the verifier waits 3 s for the band's pages)
  if (!finished()) {
    const now = Date.now(), a = Math.max(x(now - 3250), G.L), b = x(now);
    if (b > G.L) {
      g.fillStyle = 'rgba(11,11,11,.035)';
      g.fillRect(a, A.y0, b - a, B.y1 - A.y0);
      if (b - a > 54) { g.fillStyle = COL.muted; g.font = font(400, 10.5); g.textBaseline = 'top'; g.fillText('se judecă', a + 6, A.y0 + 5); }
    }
  }

  const cyA = (A.y0 + A.y1) / 2, cyB = (B.y0 + B.y1) / 2;
  const shapeOf = (i) => (i.group === 'click' ? 30 : i.group === 'key' ? 16 : 0);
  const vis = S.items.filter((i) => i.t >= t0 - 1000 && i.t <= t1 + 1000);

  // pairing lines first, so marks sit on top
  g.strokeStyle = 'rgba(10,172,35,.35)'; g.lineWidth = 1;
  g.beginPath();
  for (const i of vis) {
    const h = shapeOf(i);
    if (i.status !== 'human' || !h) continue; // moves get no line: too many, they would hide the clicks and keys
    const xa = x(i.t), xb = x(i.t + (i.dt ?? 0));
    g.moveTo(xa, cyA + h / 2);
    g.lineTo(xb, cyB - h / 2);
  }
  g.stroke();

  for (const i of vis) {
    const c = catOf(i), h = shapeOf(i), xa = x(i.t);
    g.fillStyle = COL[c];
    if (h) { g.beginPath(); g.roundRect(xa - 1.5, cyA - h / 2, 3, h, 1.5); g.fill(); } else { g.beginPath(); g.arc(xa, A.y1 - 10, 2.2, 0, Math.PI * 2); g.fill(); }
    if (c === 'human') {
      const xb = x(i.t + (i.dt ?? 0));
      if (h) { g.beginPath(); g.roundRect(xb - 1.5, cyB - h / 2, 3, h, 1.5); g.fill(); } else { g.beginPath(); g.arc(xb, B.y0 + 10, 2.2, 0, Math.PI * 2); g.fill(); }
    } else if (c !== 'none') {
      const r = h ? 4.5 : 3, cy = h ? cyB : B.y0 + 10;
      g.strokeStyle = COL[c]; g.lineWidth = 1.8; g.lineCap = 'round';
      g.beginPath(); g.moveTo(xa - r, cy - r); g.lineTo(xa + r, cy + r); g.moveTo(xa + r, cy - r); g.lineTo(xa - r, cy + r); g.stroke();
    }
  }

  if (hover && hover.t >= t0 && hover.t <= t1) {
    g.fillStyle = 'rgba(11,11,11,.12)';
    g.fillRect(Math.round(x(hover.t)) - 0.5, A.y0, 1, B.y1 - A.y0);
  }
  g.restore();

  if (!vis.length) {
    g.fillStyle = COL.muted; g.font = font(400, 13); g.textBaseline = 'middle';
    const msg = S.items.length ? 'Niciun input în acest interval.' : 'Așteaptă primul input al studentului.';
    g.fillText(msg, G.L + plotW / 2 - g.measureText(msg).width / 2, (A.y1 + B.y0) / 2);
  }
}

$('tl').addEventListener('pointermove', (ev) => {
  if (!S) return;
  const rect = $('tl').getBoundingClientRect();
  const mx = ev.clientX - rect.left, W = rect.width;
  const { plotW } = layout(W);
  const [t0, t1] = domain();
  const tAt = t0 + ((mx - G.L) / plotW) * (t1 - t0);
  const pxPerMs = plotW / (t1 - t0);
  let best = null, bd = 8;
  for (const i of S.items) {
    const d = Math.abs(i.t - tAt) * pxPerMs - (i.group === 'move' ? 0 : 1.5); // prefer clicks and keys over moves
    if (d < bd) { bd = d; best = i; }
  }
  hover = best;
  const tip = $('tip');
  if (!best) { tip.hidden = true; draw(); return; }
  const c = catOf(best);
  const detail = c === 'human'
    ? (best.dt ? `Are pereche în jurnalul semnat de brățară, la ${Math.abs(best.dt)} ms distanță.` : 'Are pereche în jurnalul semnat de brățară.')
    : why(best);
  tip.innerHTML = `<b>${KIND[best.kind] ?? best.kind}</b>${best.n > 1 ? ` ×${best.n}` : ''} <span class="tt">${hmsms(best.t)}</span>
    <div class="tc"><span class="dot ${CAT[c].cls}"></span>${CAT[c].label}</div><div>${detail}</div>`;
  tip.hidden = false;
  const tw = tip.offsetWidth;
  tip.style.left = `${Math.min(Math.max(mx + 14, 0), W - tw)}px`;
  tip.style.top = '4px';
  if (mx + 14 + tw > W) tip.style.left = `${Math.max(mx - tw - 14, 0)}px`;
  draw();
});
$('tl').addEventListener('pointerleave', () => { hover = null; $('tip').hidden = true; draw(); });

// ------------------------------------------------------------------ independent re-check, in this browser

const tick = (ok, yes, no) => (ok ? `<span class="t-human">✓ ${yes}</span>` : `<span class="t-bot">✗ ${no}</span>`);

$('recheck').onclick = async () => {
  $('re').hidden = false;
  $('re-body').innerHTML = '<p class="empty-row">Descarc dovezile și verific totul aici, în browser…</p>';
  $('re').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  try {
    const { evidence, site_log } = await getJ(`/api/teacher/exams/${encodeURIComponent(sel)}/evidence`);
    if (!site_log.length) { $('re-body').innerHTML = '<p class="empty-row">Pagina studentului trimite jurnalul ei la final. Re-verifică după ce studentul trimite examenul.</p>'; return; }
    const chain = cfg.chains[0];
    const r = await recheck(evidence, site_log, chain ? { rpc: chain.rpc, device_registry: chain.device_registry } : null);
    const n = r.pages.length;
    const sigs = r.pages.filter((p) => p.signature && p.digest).length;
    const linked = r.pages.filter((p) => p.chain !== 'BROKEN').length;
    const lists = r.pages.filter((p) => p.events !== false && p.counts !== false).length;
    const rows = [
      ['Brățara', r.device ? `${tick(r.device.id_matches_key, 'identitatea corespunde cheii publice', 'identitatea nu corespunde cheii')}${r.device.on_chain ? ` · pe ${esc(net(chain?.network))}: ${r.device.on_chain === 'active' ? '<span class="t-human">activă</span>' : `<span class="t-bot">${esc(r.device.on_chain)}</span>`}` : ''}` : '<span class="t-bot">lipsă</span>'],
      ['Semnături P-256', tick(sigs === n, `${sigs} din ${n} pagini`, `${sigs} din ${n} pagini`)],
      ['Lanțul paginilor', tick(linked === n, 'nerupt', `${n - linked} legături rupte`)],
      ['Listele de evenimente', tick(lists === n, `${lists} din ${n} corespund hash-ului semnat`, `${n - lists} nu corespund`)],
      ['Inputuri, recalculat aici', `${r.summary.human} din ${r.summary.total} cu mușchi (${pct(r.summary.human_ratio)})`],
      ['Concordă cu verificatorul', r.agrees_with_server === undefined ? '<span class="muted">—</span>' : tick(r.agrees_with_server, 'da', 'NU')],
      ['Dovezi alterate', r.problems.length ? `<span class="t-bot">${esc(r.problems.join('; '))}</span>` : '<span class="t-human">niciuna</span>'],
    ];
    $('re-body').innerHTML = `<dl class="kv">${rows.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join('')}</dl>`;
  } catch (e) { $('re-body').innerHTML = `<p class="empty-row t-bot">${esc(e.message)}</p>`; }
};

init();
