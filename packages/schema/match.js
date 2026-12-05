// Cross-check: does every input the web page saw have a matching input in the band-signed list?
// Used live by the verifier and again, independently, by the site (sdk.recheck). Plain ES module.
//
// Statuses, per input the page saw:
//   human      matched an OS event the band bound to a muscle burst / arm motion
//   no_muscle  matched an OS event, but the band found no muscle or motion for it
//   injected   matched an OS event that carried the OS "injected" flag (SendInput, AutoHotkey, ...)
//   site_only  the page saw it, the band-signed list has nothing (browser automation, tampered app, no band)

export const STATUSES = ['human', 'no_muscle', 'injected', 'site_only'];
const DISCRETE = new Set(['btn_down', 'btn_up', 'key_down', 'key_up']);
const GROUP = { move: 'move', btn_down: 'click', btn_up: 'click', key_down: 'key', key_up: 'key', wheel: 'wheel' };

export const DEFAULTS = { tol: 60, maxSkew: 500, bin: 100 };

const median = (a) => {
  const s = [...a].sort((x, y) => x - y);
  const m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
};

const statusOf = (b) => (b.injected ? 'injected' : b.bound ? 'human' : 'no_muscle');

/** Band events (from signed pages) to the matcher's shape: utc ms = t(µs)/1000 + utc_off. */
export function bandEventsOf(page, events) {
  return events.map((e) => ({ ...e, key: `${page.seq}:${e.id}`, utc: e.t / 1000 + page.utc_off }));
}

/**
 * @param band  [{key, utc, kind, btn, key_class, injected, bound}]
 * @param site  [{t, kind, btn?, key_class?}]  t = epoch ms as seen by the page
 * @param opts  {tol, maxSkew, bin, offset, covered(t) -> bool, used: Set}
 * @returns {items, offset, pairs}
 */
export function crossCheck(band, site, opts = {}) {
  const o = { ...DEFAULTS, ...opts };
  const used = o.used ?? new Set();
  const covered = o.covered ?? (() => band.length > 0);
  const byKind = new Map();
  for (const b of band) {
    if (!byKind.has(b.kind)) byKind.set(b.kind, []);
    byKind.get(b.kind).push(b);
  }

  // 1. clock offset between the band list and the page, from the nearest same-kind discrete pairs
  const diffs = [];
  for (const s of site) {
    if (!DISCRETE.has(s.kind)) continue;
    let best = null;
    for (const b of byKind.get(s.kind) ?? []) {
      const d = b.utc - s.t;
      if (Math.abs(d) <= o.maxSkew && (best === null || Math.abs(d) < Math.abs(best))) best = d;
    }
    if (best !== null) diffs.push(best);
  }
  const offset = diffs.length >= 3 ? median(diffs) : diffs.length ? (o.offset ?? median(diffs)) : (o.offset ?? 0);

  const items = [];
  // 2. clicks and keys: one-to-one, nearest in time, same button / key class preferred
  for (const s of [...site].filter((x) => DISCRETE.has(x.kind)).sort((a, b) => a.t - b.t)) {
    let best = null;
    let bestScore = Infinity;
    for (const b of byKind.get(s.kind) ?? []) {
      if (used.has(b.key)) continue;
      const dt = Math.abs(b.utc - offset - s.t);
      if (dt > o.tol) continue;
      const same = s.kind.startsWith('btn') ? (s.btn ?? 'left') === (b.btn ?? 'left') : (s.key_class ?? 'other') === (b.key_class ?? 'other');
      const score = dt + (same ? 0 : o.tol);
      if (score < bestScore) { bestScore = score; best = b; }
    }
    if (best) {
      used.add(best.key);
      items.push({ t: s.t, kind: s.kind, group: GROUP[s.kind], status: statusOf(best), band: [best.key], dt: Math.round(best.utc - offset - s.t) });
    } else {
      items.push({ t: s.t, kind: s.kind, group: GROUP[s.kind], status: 'site_only', reason: covered(s.t) ? 'no_match' : 'no_band', band: [] });
    }
  }

  // 3. moves and wheel: per time bin, the page saw motion, did the band list have any?
  for (const kind of ['move', 'wheel']) {
    const bins = new Map();
    for (const s of site) {
      if (s.kind !== kind) continue;
      const k = Math.floor(s.t / o.bin) * o.bin;
      bins.set(k, (bins.get(k) ?? 0) + 1);
    }
    for (const [t0, n] of [...bins.entries()].sort((a, b) => a[0] - b[0])) {
      const t1 = t0 + o.bin;
      const hits = (byKind.get(kind) ?? []).filter((b) => b.utc - offset >= t0 - o.tol && b.utc - offset <= t1 + o.tol);
      if (!hits.length) {
        items.push({ t: t0, kind, group: GROUP[kind], n, status: 'site_only', reason: covered(t0) ? 'no_match' : 'no_band', band: [] });
        continue;
      }
      const inj = hits.filter((b) => b.injected).length;
      const bound = hits.filter((b) => b.bound && !b.injected).length;
      const status = inj * 2 >= hits.length ? 'injected' : bound * 2 >= hits.length ? 'human' : 'no_muscle';
      items.push({ t: t0, kind, group: GROUP[kind], n, status, band: hits.map((b) => b.key) });
    }
  }

  items.sort((a, b) => a.t - b.t);
  return { items, offset, pairs: diffs.length };
}

export function summarize(items) {
  const by = Object.fromEntries(STATUSES.map((s) => [s, 0]));
  const groups = {};
  for (const it of items) {
    by[it.status]++;
    const g = (groups[it.group] ??= { n: 0, human: 0 });
    g.n++;
    if (it.status === 'human') g.human++;
  }
  const total = items.length;
  return {
    total,
    ...by,
    human_ratio: total ? by.human / total : 0,
    groups,
    unbound: items.filter((i) => i.status !== 'human').map((i) => ({ t: Math.round(i.t), kind: i.group, reason: i.status === 'site_only' ? i.reason ?? 'site_only' : i.status })),
  };
}

/** KeyboardEvent.code -> key class. The page classifies and throws the key away: no key codes leave it. */
export function keyClassOfCode(code = '') {
  if (/^Key[A-Z]$/.test(code)) return 'letter';
  if (/^(Digit|Numpad)[0-9]$/.test(code)) return 'digit';
  if (code === 'Space') return 'space';
  if (code === 'Enter' || code === 'NumpadEnter') return 'enter';
  if (code === 'Backspace') return 'backspace';
  if (/^(Shift|Control|Alt|Meta|OS)(Left|Right)?$/.test(code) || code === 'CapsLock') return 'modifier';
  return 'other';
}

/** Windows virtual-key code -> key class (what the OS hook sees). */
export function keyClassOfVk(vk) {
  if (vk >= 0x41 && vk <= 0x5a) return 'letter';
  if ((vk >= 0x30 && vk <= 0x39) || (vk >= 0x60 && vk <= 0x69)) return 'digit';
  if (vk === 0x20) return 'space';
  if (vk === 0x0d) return 'enter';
  if (vk === 0x08) return 'backspace';
  if ([0x10, 0x11, 0x12, 0x14, 0x5b, 0x5c, 0xa0, 0xa1, 0xa2, 0xa3, 0xa4, 0xa5].includes(vk)) return 'modifier';
  return 'other';
}

// ---------------------------------------------------------------- shared by every verifier build

const SITE_KINDS = new Set(['move', 'btn_down', 'btn_up', 'key_down', 'key_up', 'wheel']);
const SITE_BUTTONS = new Set(['none', 'left', 'right', 'middle', 'x1', 'x2']);
const SITE_KEY_CLASSES = new Set(['none', 'letter', 'digit', 'space', 'enter', 'backspace', 'modifier', 'other']);

/**
 * How far a page's timestamps run behind the server clock, plus the delay before they reach the server:
 * the smallest (arrival - t) seen in the last 10 to 20 s. The live judge waits for this on top of its match
 * delay, so input from a page whose clock is off is not judged before the band's pages have arrived.
 */
export class SiteLag {
  constructor(windowMs = 10_000) { this.windowMs = windowMs; this.cur = Infinity; this.prev = Infinity; this.since = 0; }
  note(t, arrivedAt) {
    if (arrivedAt - this.since > this.windowMs) { this.prev = this.cur; this.cur = Infinity; this.since = arrivedAt; }
    this.cur = Math.min(this.cur, arrivedAt - t);
  }
  get value() { const v = Math.min(this.cur, this.prev); return Number.isFinite(v) ? v : 0; }
}

/**
 * One event sent by a web page, reduced to the fields we define: t, kind, btn (clicks), key_class (keys).
 * Whatever else a page might send (key codes, coordinates, text) is dropped here. Returns null if unusable.
 */
export function cleanSiteEvent(e, startedAt, now) {
  if (typeof e?.t !== 'number' || !Number.isFinite(e.t) || !SITE_KINDS.has(e.kind)) return null;
  if (e.t < startedAt - 2000 || e.t > now + 5000) return null;
  const ev = { t: e.t, kind: e.kind };
  if (e.kind.startsWith('btn')) ev.btn = SITE_BUTTONS.has(e.btn) ? e.btn : 'left';
  if (e.kind.startsWith('key')) ev.key_class = SITE_KEY_CLASSES.has(e.key_class) ? e.key_class : 'other';
  return ev;
}

/** Pass rules per policy. */
export const POLICIES = {
  normal: { minHumanRatio: 0.8, maxBadRatio: 0.02 },
  strict: { minHumanRatio: 0.9, maxBadRatio: 0 },
};

/** Why a session fails (empty list = pass). `sum` is summarize(items). */
export function verdictReasons({ deviceId, pageCount, sum, rejectedPages, policy = 'normal' }) {
  const pol = POLICIES[policy] ?? POLICIES.normal;
  const bad = sum.injected + sum.site_only;
  const reasons = [];
  if (!deviceId) reasons.push('no_band_linked');
  if (!pageCount) reasons.push('no_signed_pages');
  if (!sum.total) reasons.push('no_input');
  if (sum.total && sum.human_ratio < pol.minHumanRatio) reasons.push('low_human_ratio');
  if (sum.total && bad / sum.total > pol.maxBadRatio) reasons.push('unbound_input');
  if (rejectedPages) reasons.push('rejected_pages');
  return reasons;
}
