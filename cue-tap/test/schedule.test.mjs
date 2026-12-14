import assert from 'node:assert/strict';
import { nextCue, inWindow, nextWindowStart, zonedToUtc, validateSettings } from '../src/schedule.js';

const NY = 'America/New_York';
const base = { mode: 'fixed', everyMin: 7, perHour: 4, start: '08:00', end: '21:00', tz: NY };

// 10:00 New York on Dec 14 2026 (UTC-5) = 15:00 UTC
const t10 = Date.UTC(2026, 11, 14, 15, 0);
assert.equal(zonedToUtc(2026, 12, 14, 10, 0, NY), t10);
assert.equal(nextCue(t10, base), t10 + 7 * 60000);
assert.ok(inWindow(t10, base));

// 20:57 -> next would be 21:04, outside; so tomorrow 08:00 + 7 min
const t2057 = zonedToUtc(2026, 12, 14, 20, 57, NY);
assert.equal(nextCue(t2057, base), zonedToUtc(2026, 12, 15, 8, 7, NY));

// 05:00 -> today 08:07
const t5 = zonedToUtc(2026, 12, 14, 5, 0, NY);
assert.equal(nextCue(t5, base), zonedToUtc(2026, 12, 14, 8, 7, NY));

// DST: March 8 2027 is the day after spring-forward (Mar 14 2027 actually). Use Mar 14 2027.
const beforeDst = zonedToUtc(2027, 3, 13, 22, 0, NY);
assert.equal(nextCue(beforeDst, base), zonedToUtc(2027, 3, 14, 8, 7, NY));
assert.equal(new Date(zonedToUtc(2027, 3, 14, 8, 7, NY)).toISOString(), '2027-03-14T12:07:00.000Z');

// Overnight window 22:00-06:00
const night = { ...base, start: '22:00', end: '06:00' };
assert.ok(inWindow(zonedToUtc(2026, 12, 14, 23, 0, NY), night));
assert.ok(!inWindow(zonedToUtc(2026, 12, 14, 12, 0, NY), night));
assert.equal(nextWindowStart(zonedToUtc(2026, 12, 14, 12, 0, NY), night), zonedToUtc(2026, 12, 14, 22, 0, NY));

// Random: ~4 an hour, gaps between 6 and 24 minutes; average near 15
const r = { ...base, mode: 'random' };
let sum = 0, n = 2000, lo = 1e9, hi = 0;
for (let i = 0; i < n; i++) { const g = nextCue(t10, r) - t10; sum += g; lo = Math.min(lo, g); hi = Math.max(hi, g); }
assert.ok(lo >= 6 * 60000 && hi <= 24 * 60000, `${lo} ${hi}`);
assert.ok(Math.abs(sum / n / 60000 - 15) < 1, String(sum / n / 60000));

// Other zones
assert.equal(new Date(zonedToUtc(2026, 7, 1, 8, 0, 'Europe/London')).toISOString(), '2026-07-01T07:00:00.000Z');
assert.equal(new Date(zonedToUtc(2026, 7, 1, 8, 0, 'Asia/Kolkata')).toISOString(), '2026-07-01T02:30:00.000Z');

const v = validateSettings({ mode: 'fixed', everyMin: '0', start: '8:00', end: '21:00', tz: 'Nowhere/X' });
assert.equal(v.errs.length, 2);
assert.equal(validateSettings({ mode: 'random', perHour: 4, start: '08:00', end: '21:00', tz: NY, words: '  ' }).s.words, 'Let go … Let God');
console.log('schedule tests passed');
