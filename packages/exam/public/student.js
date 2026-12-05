import { PerplexSession } from '/sdk/perplex-sdk.js';

const $ = (id) => document.getElementById(id);
const STEPS = ['s-name', 's-link', 's-gate', 's-q', 's-wait', 's-done'];
const show = (id) => { for (const s of STEPS) $(s).hidden = s !== id; };
const api = async (path, body) => {
  const r = await fetch(path, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
  const j = await r.json();
  if (j.error) throw new Error(j.error);
  return j;
};

const NET = { 'base-sepolia': 'Base Sepolia', sepolia: 'Ethereum Sepolia', local: 'lanțul local' };

export const REASONS = {
  no_band_linked: 'nicio brățară legată de cont',
  no_signed_pages: 'brățara nu a trimis nicio pagină semnată',
  no_input: 'niciun input',
  low_human_ratio: 'prea puține inputuri au avut un mușchi în spate',
  unbound_input: 'inputuri generate de un program sau văzute doar de browser',
  rejected_pages: 'pagini respinse (semnătură greșită, reluate sau lanț rupt)',
};

let exam = null;       // { session_id, questions, ... }
let perplex = null;    // PerplexSession
let bandLinked = false;
const answers = {};
let qi = 0;

// ------------------------------------------------------------------ 1. name

$('f-name').onsubmit = async (e) => {
  e.preventDefault();
  const btn = e.submitter ?? $('f-name').querySelector('button');
  $('name-err').textContent = '';
  if (!$('name').value.trim()) { $('name-err').textContent = 'Scrie-ți numele.'; return; }
  btn.disabled = true;
  try {
    exam = await api('/api/exam/start', { name: $('name').value });
    bandLinked = !!exam.device_id;
    perplex = new PerplexSession({ verifierUrl: exam.verifier_url, sessionId: exam.session_id, clientToken: exam.client_token, onMessage }).start();
    $('live').hidden = false;
    if (exam.status === 'link_required') { show('s-link'); $('code').focus(); } else toGate();
  } catch (err) { $('name-err').textContent = err.message; btn.disabled = false; }
};

// ------------------------------------------------------------------ 2. link the band

$('code').oninput = () => {
  $('code').value = $('code').value.replace(/\D/g, '').slice(0, 6);
  if ($('code').value.length === 6) link();
};
$('f-link').onsubmit = (e) => { e.preventDefault(); link(); };
async function link() {
  $('link-err').textContent = '';
  try { await perplex.link($('code').value); bandLinked = true; toGate(); }
  catch (e) { $('link-err').textContent = e.message === 'wrong or expired code' ? 'Cod greșit sau expirat. Cere altul din aplicație.' : e.message; $('code').select(); }
}
$('skip').onclick = () => toGate();

// ------------------------------------------------------------------ 3. the start button is the captcha
// The page timestamps the press exactly as the SDK does, then waits for the verifier's judgement of that one input.

const GATE_MSG = {
  idle: 'Apasă cu mâna pe care porți brățara.<br><span class="muted">Brățara confirmă că mușchiul tău a făcut click-ul.</span>',
  verifying: 'Brățara verifică dacă mușchiul tău a făcut click-ul…',
  human: 'Mușchiul tău a făcut click-ul. <b>Ești om.</b>',
  no_muscle: 'Brățara a văzut click-ul, dar mușchiul nu s-a mișcat.',
  injected: 'Click-ul a fost generat de un program, nu de mâna ta.',
  no_match: 'Doar browserul a văzut click-ul. L-a generat un program.',
  no_band: 'Brățara nu transmite. Verifică aplicația Perplex de pe laptop.',
  unlinked: 'Fără brățară, nimic nu dovedește că ai apăsat tu.<br><span class="muted">Profesorul va vedea asta.</span>',
  timeout: 'Verificatorul nu a răspuns la timp.',
};
let gate = null; // { t, kind, timer }

function toGate() { show('s-gate'); setGate('idle'); }

function setGate(state, msgKey = state) {
  const g = $('gate');
  g.dataset.state = state === 'human' ? 'human' : state === 'idle' || state === 'verifying' ? state : state === 'unlinked' ? 'noband' : 'fail';
  g.disabled = state !== 'idle';
  $('gate-label').textContent = state === 'verifying' ? 'Verific…' : 'Începe';
  $('gate-msg').innerHTML = GATE_MSG[msgKey];
  $('gate-actions').hidden = state === 'idle' || state === 'verifying' || state === 'human';
  $('gate-retry').hidden = state === 'unlinked';
  $('gate-go').textContent = state === 'unlinked' ? 'Continuă fără brățară' : 'Continuă oricum';
  if (!$('gate-actions').hidden) $('gate-retry').hidden ? $('gate-go').focus() : $('gate-retry').focus();
}

const stamp = (e) => Math.round(performance.timeOrigin + e.timeStamp);
$('gate').addEventListener('pointerdown', (e) => { if ($('gate').dataset.state === 'idle') gate = { t: stamp(e), kind: 'btn_down' }; });
$('gate').addEventListener('keydown', (e) => { if ((e.key === 'Enter' || e.key === ' ') && $('gate').dataset.state === 'idle') gate = { t: stamp(e), kind: 'key_down' }; });
$('gate').addEventListener('click', () => {
  if ($('gate').dataset.state !== 'idle' || !gate) return;
  if (!bandLinked) { setGate('unlinked'); return; }
  setGate('verifying');
  gate.timer = setTimeout(() => { gate = null; setGate('fail', 'timeout'); }, 8000);
});
$('gate-retry').onclick = () => { gate = null; setGate('idle'); $('gate').focus(); };
$('gate-go').onclick = () => startQuestions();

function judgeGate(items) {
  if (!gate?.timer) return;
  const it = items.find((i) => i.kind === gate.kind && Math.abs(i.t - gate.t) <= 2);
  if (!it) return;
  clearTimeout(gate.timer);
  gate = null;
  if (it.status === 'human') { setGate('human'); setTimeout(startQuestions, 1100); }
  else if (it.status === 'site_only') setGate('fail', it.reason === 'no_band' ? 'no_band' : 'no_match');
  else setGate('fail', it.status);
}

// ------------------------------------------------------------------ 4. questions

function startQuestions() {
  if (!$('s-q').hidden) return;
  qi = 0;
  show('s-q');
  renderQuestion();
}

function renderQuestion() {
  const qs = exam.questions, q = qs[qi];
  $('q-n').textContent = `Întrebarea ${qi + 1} din ${qs.length}`;
  $('q-progress').setAttribute('aria-valuenow', String(qi + 1));
  $('q-bar').style.width = `${((qi + 1) / qs.length) * 100}%`;
  $('q-label').textContent = q.label ?? '';
  $('q-prompt').textContent = q.prompt;
  $('q-back').style.visibility = qi === 0 ? 'hidden' : 'visible';
  $('q-next').textContent = qi === qs.length - 1 ? 'Trimite' : 'Mai departe';
  if (q.kind === 'choice') {
    $('q-body').innerHTML = `<div class="choices" role="group" aria-label="Variante">${q.options.map((o) =>
      `<button type="button" class="choice" aria-pressed="${answers[q.id] === o}" data-v="${o}">${o}</button>`).join('')}</div>`;
    for (const b of $('q-body').querySelectorAll('.choice')) b.onclick = () => {
      answers[q.id] = b.dataset.v;
      for (const x of $('q-body').querySelectorAll('.choice')) x.setAttribute('aria-pressed', String(x === b));
      setTimeout(() => { if (exam.questions[qi] === q) next(); }, 260);
    };
  } else {
    $('q-body').innerHTML = `<label class="sr" for="answer">Răspunsul tău</label><input id="answer" class="answer" type="text" inputmode="decimal" autocomplete="off" value="${answers[q.id] ?? ''}">`;
    const a = $('answer');
    a.oninput = () => { answers[q.id] = a.value.trim(); };
    a.onkeydown = (e) => { if (e.key === 'Enter') next(); };
    a.focus();
  }
  $('s-q').style.animation = 'none'; void $('s-q').offsetWidth; $('s-q').style.animation = '';
}

function next() { if (qi < exam.questions.length - 1) { qi++; renderQuestion(); } else finish(); }
$('q-next').onclick = next;
$('q-back').onclick = () => { if (qi > 0) { qi--; renderQuestion(); } };

// ------------------------------------------------------------------ live state from the verifier

function onMessage(m) {
  if (m.type === 'items') judgeGate(m.items);
  if (m.type === 'linked') bandLinked = true;
  if (m.type === 'state' || m.type === 'snapshot') {
    const s = m.type === 'state' ? m : m.state;
    if (s.device_id) bandLinked = true;
    const h = s.human_live;
    let cls = 'none', txt = 'fără brățară';
    if (s.device_id && !s.band_online) { cls = 'warn'; txt = 'brățara nu transmite'; }
    else if (s.device_id && h == null) { cls = 'human'; txt = 'brățara e conectată'; }
    else if (s.device_id) { cls = h >= 0.9 ? 'human' : h >= 0.6 ? 'warn' : 'bot'; txt = `om · ${Math.round(h * 100)}%`; }
    $('live-dot').className = `dot ${cls}`;
    $('live-t').textContent = txt;
  }
}

// ------------------------------------------------------------------ 5. finish

async function finish() {
  show('s-wait');
  $('live').hidden = true;
  perplex.stop();
  try {
    const r = await api('/api/exam/finish', { session_id: exam.session_id, answers, site_log: perplex.log });
    renderResult(r);
  } catch (e) { $('wait-err').textContent = `Nu s-a putut trimite: ${e.message}`; }
}

function renderResult(r) {
  show('s-done');
  $('grade').textContent = String(r.grade).replace('.', ',');
  const c = r.verdict.claims, s = c.summary;
  const pct = Math.round(s.human_ratio * 100);
  const line = s.n_ev ? `${s.n_bound} din ${s.n_ev} inputuri (${pct}%) au venit de la mușchiul tău.` : 'Nu s-a înregistrat niciun input.';
  const why = c.reasons?.length ? ` Motiv: ${c.reasons.map((x) => REASONS[x] ?? x).join('; ')}.` : '';
  $('verdict').innerHTML = c.pass
    ? `<span class="chip human"><span class="dot human"></span>Om confirmat</span><p class="v-line">${line}</p>`
    : `<span class="chip ${c.device ? 'bot' : 'none'}"><span class="dot ${c.device ? 'bot' : 'none'}"></span>Neconfirmat</span><p class="v-line">${line}${why}</p>`;
  const rows = [
    ['Inputuri cu mușchi', `${s.n_bound} din ${s.n_ev}`],
    ['Generate de un program', `${s.n_inj + (s.n_site_only ?? 0)}`],
    ['Pagini semnate de brățară', `${c.pages.count}`],
    ['Rezultat semnat (JWS)', r.verdict.verified ? 'semnătură verificată de platformă' : `neverificat: ${r.verdict.error ?? ''}`],
  ];
  for (const ch of c.session_anchor?.chains ?? []) {
    rows.push([`Pe ${NET[ch.network] ?? ch.network}`, ch.explorer ? `<a href="${ch.explorer}" target="_blank" rel="noopener">tranzacția ↗</a>` : ch.status]);
  }
  $('kv').innerHTML = rows.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join('');
}
