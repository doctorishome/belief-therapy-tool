// Timing rules for cue taps: fixed or random gaps, only inside the member's active hours,
// worked out in the member's own time zone.

const MIN = 60_000;

function partsIn(ms, tz) {
  const f = new Intl.DateTimeFormat('en-US', {
    timeZone: tz, hourCycle: 'h23',
    year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit',
  });
  const p = {};
  for (const { type, value } of f.formatToParts(new Date(ms))) p[type] = value;
  return { y: +p.year, mo: +p.month, d: +p.day, h: +p.hour % 24, mi: +p.minute, s: +p.second };
}

function offsetAt(ms, tz) {
  const p = partsIn(ms, tz);
  const asUtc = Date.UTC(p.y, p.mo - 1, p.d, p.h, p.mi, p.s);
  return asUtc - Math.floor(ms / 1000) * 1000;
}

// UTC instant of a wall-clock time in tz (day may overflow; Date.UTC normalizes it).
export function zonedToUtc(y, mo, d, h, mi, tz) {
  const guess = Date.UTC(y, mo - 1, d, h, mi);
  let t = guess - offsetAt(guess, tz);
  const t2 = guess - offsetAt(t, tz);
  if (t2 !== t) t = t2;
  return t;
}

export function toMinutes(hhmm) {
  const m = /^(\d{1,2}):(\d{2})$/.exec(String(hhmm || ''));
  if (!m) return null;
  const h = +m[1], mi = +m[2];
  if (h > 23 || mi > 59) return null;
  return h * 60 + mi;
}

export function inWindow(ms, s) {
  const p = partsIn(ms, s.tz);
  const m = p.h * 60 + p.mi;
  const a = toMinutes(s.start), b = toMinutes(s.end);
  if (a === b) return true;                 // same start and end = all day
  if (a < b) return m >= a && m < b;
  return m >= a || m < b;                   // overnight, e.g. 22:00 to 06:00
}

export function nextWindowStart(afterMs, s) {
  const a = toMinutes(s.start);
  const p = partsIn(afterMs, s.tz);
  for (let k = 0; k <= 2; k++) {
    const t = zonedToUtc(p.y, p.mo, p.d + k, Math.floor(a / 60), a % 60, s.tz);
    if (t > afterMs) return t;
  }
  return afterMs + 24 * 60 * MIN;
}

export function gapMs(s, rand = Math.random) {
  if (s.mode === 'random') {
    const mean = 60 / s.perHour;                         // minutes
    return Math.max(MIN, Math.round((0.4 + 1.2 * rand()) * mean * MIN));
  }
  return s.everyMin * MIN;
}

// Next time a cue should fire, strictly after nowMs.
export function nextCue(nowMs, s, rand = Math.random) {
  const cand = nowMs + gapMs(s, rand);
  if (inWindow(cand, s)) return cand;
  const start = nextWindowStart(nowMs, s);
  // If the window opens before the candidate gap is over, still wait a full gap from the opening.
  return start + gapMs(s, rand);
}

export function validateSettings(x) {
  const s = {
    mode: x.mode === 'random' ? 'random' : 'fixed',
    everyMin: Math.round(Number(x.everyMin)),
    perHour: Math.round(Number(x.perHour)),
    start: String(x.start || ''),
    end: String(x.end || ''),
    tz: String(x.tz || ''),
    words: String(x.words || '').trim().slice(0, 80),
  };
  const errs = [];
  if (s.mode === 'fixed' && !(s.everyMin >= 1 && s.everyMin <= 240)) errs.push('Choose a fixed time between 1 and 240 minutes.');
  if (s.mode === 'random' && !(s.perHour >= 1 && s.perHour <= 30)) errs.push('Choose between 1 and 30 taps an hour.');
  if (!Number.isFinite(s.everyMin)) s.everyMin = 10;
  if (!Number.isFinite(s.perHour)) s.perHour = 4;
  if (toMinutes(s.start) === null || toMinutes(s.end) === null) errs.push('Choose a start and end time.');
  try { new Intl.DateTimeFormat('en-US', { timeZone: s.tz }); } catch { errs.push('Time zone not recognized.'); }
  if (!s.tz) errs.push('Time zone missing.');
  if (!s.words) s.words = 'Let go … Let God';
  return { s, errs };
}
