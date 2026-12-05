import { PerplexSession } from '/sdk/perplex-sdk.js';

const $ = (id) => document.getElementById(id);
const show = (id) => { for (const s of ['s-login', 's-link', 's-exam', 's-result']) $(s).classList.toggle('hidden', s !== id); };
const api = async (path, body) => {
  const r = await fetch(path, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
  const j = await r.json();
  if (j.error) throw new Error(j.error);
  return j;
};

export const REASONS = {
  no_band_linked: 'nicio brățară legată de cont',
  no_signed_pages: 'brățara nu a trimis nicio pagină semnată',
  no_input: 'niciun input',
  low_human_ratio: 'prea puține inputuri legate de un mușchi',
  unbound_input: 'inputuri fără mușchi în spate (injectate sau văzute doar de browser)',
  rejected_pages: 'pagini respinse (semnătură greșită, replay sau lanț rupt)',
};

let exam = null;
let perplex = null;
let lastAnchor = null;

$('start').onclick = async () => {
  $('login-err').textContent = '';
  try {
    exam = await api('/api/exam/start', { name: $('name').value });
    perplex = new PerplexSession({ verifierUrl: exam.verifier_url, sessionId: exam.session_id, clientToken: exam.client_token, onMessage }).start();
    renderQuestions(exam.questions);
    if (exam.status === 'link_required') { show('s-link'); $('code').focus(); } else show('s-exam');
  } catch (e) { $('login-err').textContent = e.message; }
};
$('name').onkeydown = (e) => { if (e.key === 'Enter') $('start').click(); };

$('link').onclick = async () => {
  $('link-err').textContent = '';
  try { await perplex.link($('code').value.trim()); show('s-exam'); } catch (e) { $('link-err').textContent = e.message === 'wrong or expired code' ? 'Cod greșit sau expirat' : e.message; }
};
$('code').onkeydown = (e) => { if (e.key === 'Enter') $('link').click(); };
$('skip').onclick = (e) => { e.preventDefault(); show('s-exam'); };

function renderQuestions(qs) {
  $('questions').innerHTML = qs.map((q, i) => `
    <div class="q"><b>${i + 1}. ${q.text}</b>
      ${q.free ? `<textarea name="${q.id}" placeholder="Scrie aici…"></textarea>`
        : `<div class="opts">${q.options.map((o, j) => `<label class="opt"><input type="radio" name="${q.id}" value="${j}">${o}</label>`).join('')}</div>`}
    </div>`).join('');
}

function onMessage(m) {
  if (m.type === 'state' || m.type === 'snapshot') {
    const s = m.type === 'state' ? m : m.state;
    const h = s.human_live;
    $('b-human').textContent = h == null ? (s.device_id ? 'UMAN —' : 'fără brățară') : `UMAN ${Math.round(h * 100)}%`;
    $('b-dot').className = 'dot ' + (h == null ? '' : h >= 0.9 ? 'bg-g' : h >= 0.6 ? 'bg-a' : 'bg-r');
    $('b-sub').textContent = !s.device_id ? 'nimic nu dovedește că ești om' : s.band_online ? 'brățara e conectată' : 'brățara nu trimite date';
    $('b-pages').textContent = `${s.pages} pagini semnate`;
  }
  if (m.type === 'anchor') {
    const c = m.chains?.find((x) => x.status === 'final') ?? m.chains?.[0];
    if (c) { lastAnchor = c; $('b-anchor').textContent = `· ancorat pe ${c.network} (${c.status})`; }
  }
  if (m.type === 'linked') show('s-exam');
}

$('finish').onclick = async () => {
  $('finish').disabled = true;
  $('finish').textContent = 'Se verifică și se ancorează pe blockchain…';
  const answers = {};
  for (const el of document.querySelectorAll('#questions input:checked, #questions textarea')) answers[el.name] = el.value;
  perplex.stop();
  try {
    const r = await api('/api/exam/finish', { session_id: exam.session_id, answers, site_log: perplex.log });
    renderResult(r);
  } catch (e) { alertBox(e.message); }
};

function alertBox(msg) { $('finish').textContent = 'Eroare: ' + msg; }

function renderResult(r) {
  show('s-result');
  $('r-grade').textContent = `${r.grade} / 10`;
  const c = r.verdict.claims;
  $('r-verdict').innerHTML = c.pass ? '<span class="g">✓ Om confirmat</span>' : '<span class="r">✗ Nu s-a putut confirma că ești om</span>';
  $('r-reasons').textContent = c.reasons?.length ? 'Motiv: ' + c.reasons.map((x) => REASONS[x] ?? x).join('; ') : '';
  const kv = [
    ['Inputuri legate de mușchi', `${c.summary.n_bound} din ${c.summary.n_ev} (${Math.round(c.summary.human_ratio * 100)}%)`],
    ['Injectate / doar în browser', `${c.summary.n_inj} / ${c.summary.n_site_only}`],
    ['Pagini semnate de brățară', `${c.pages.count}`],
    ['Token', r.verdict.verified ? '<span class="g">verificat local cu cheia publică a verificatorului ✓</span>' : `<span class="r">neverificat: ${r.verdict.error}</span>`],
  ];
  for (const a of c.anchors ?? []) for (const ch of a.chains) kv.push([`Ancoră ${ch.network} #${a.batch_id}`, ch.explorer ? `<a href="${ch.explorer}" target="_blank">${ch.status}</a>` : `${ch.status} <span class="mono dim">${(ch.tx ?? '').slice(0, 18)}…</span>`]);
  for (const ch of c.session_anchor?.chains ?? []) kv.push([`Rezultat pe ${ch.network}`, ch.explorer ? `<a href="${ch.explorer}" target="_blank">${ch.status}</a>` : ch.status]);
  $('r-kv').innerHTML = kv.map(([k, v]) => `<div>${k}</div><div>${v}</div>`).join('');
}
