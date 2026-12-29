// ---------------------------------------------------------------------------
// Practice Room, version 2 (Dec 28, 2026): AI training cases with a Supervisor.
// Paste this whole file into the site's Backend as  backend/practice.web.js
//
// How it works
// - Each case file lives in the private CMS collection "PracticeCases"
//   (fields: title, clientName, intro, opening, caseText, casePageUrl, free, order).
//   Members never see the file; only the AI does.
// - Each member's conversation is saved in the private collection
//   "PracticeSessions" (one item per member per case), so they can leave
//   and come back. A member gets ONE practice per case: there is no "start over"
//   for members (the owner can clear one with practiceReset).
// - 100 messages per practice (MESSAGE_LIMIT), plus a few extra for the
//   final diagnosis and the printable REPORT (HARD_LIMIT).
// - The AI: if the secret ANTHROPIC_API_KEY (or Anthropic_API_Key) exists in the Secrets Manager,
//   the site calls Claude directly and pays Anthropic per use (about $1 a
//   practice). If not, it uses Wix's built-in AI and its monthly AI credits
//   (about 1 credit per reply).
// - Wix gives the page only 14 seconds to wait for the back end. Long replies
//   keep running and are saved; the page then checks back (practicePoll).
//
// Who can use it
// - PRACTICE_OPEN_TO_MEMBERS = false: only the site owner/admin (draft).
// - true: a case marked free (Walt) opens for active Counselors' Room members.
//   Other cases are sold in packs (hidden one-time pricing plans, CASE_PACKS):
//   one case $9.95, ten cases $49.95, all 20 cases $79.95. Only active members
//   can buy. A one- or ten-case pack gives credits; the member spends a credit on
//   the case they choose (a PracticeAccess item memberId_caseId). The 20-case pack
//   opens every case. Credits are worked out from the member's paid orders.
// - Free cases over time (Brian, Dec 28): while a member keeps the Counselors' Room
//   Membership, case 2 opens free at sign-up and one more case opens every
//   FREE_EVERY_DAYS days after that, counted from that member's own sign-up date.
// ---------------------------------------------------------------------------
import { Permissions, webMethod } from 'wix-web-module';
import { fetch } from 'wix-fetch';
import { secrets } from 'wix-secrets-backend.v2';
import { elevate } from 'wix-auth';
import { httpClient, auth } from '@wix/essentials';
import wixData from 'wix-data';
import { currentMember } from 'wix-members-backend';
import { members } from 'wix-members.v2';
import { orders } from 'wix-pricing-plans.v2';

const PRACTICE_OPEN_TO_MEMBERS = true;
const MEMBER_PLAN_IDS = ['e3d1c25e-0e6e-4ced-a2c3-32af360e23df', '5bc05d5f-005d-49ad-88b3-91cd1de583e7'];
const ADMIN_ROLE_ID = '00000000-0000-0000-0000-000000000001';
const MODEL = 'claude-sonnet-5-6';
const MESSAGE_LIMIT = 100;
const HARD_LIMIT = 105;
const MAX_REPLY_TOKENS = 8000;
const BUSY_MINUTES = 4;
const FREE_EVERY_DAYS = 14;   // one free case every other week
const FIRST_SCHEDULED_ORDER = 2; // case 2 opens at sign-up, case 3 two weeks later, and so on
const CASES = 'PracticeCases';
const SESSIONS = 'PracticeSessions';
const ACCESS = 'PracticeAccess';
const KEY_NAMES = ['ANTHROPIC_API_KEY', 'Anthropic_API_Key'];   // either spelling in the Secrets Manager
const OPTS = { suppressAuth: true };
// The case packs (hidden one-time pricing plans).
const CASE_PACKS = {
  one: { planId: 'b0107b59-c74c-4d9f-87e0-f57312055d15', credits: 1 },
  ten: { planId: 'cd925d2f-fd0d-4132-99f1-d1bc14cf81b8', credits: 10 },
  all: { planId: 'c4680609-590f-47fd-8b92-1865fcfb7d46', credits: 0, all: true },
};

async function whoIsAsking() {
  let memberId = '';
  try {
    const cur = /** @type {any} */ (await members.getCurrentMember());
    const m = cur && cur.member ? cur.member : cur;
    memberId = m && m._id ? String(m._id) : '';
  } catch (e) { memberId = ''; }
  if (!memberId) return { memberId: '', admin: false, member: false, memberSince: null, orders: [] };
  let admin = false;
  try {
    const roles = await currentMember.getRoles();
    admin = (roles || []).some((r) => r._id === ADMIN_ROLE_ID || r.title === 'Admin');
  } catch (e) { admin = false; }
  let member = false;
  /** @type {any[]} */
  let active = [];
  try {
    const list = /** @type {any} */ (await orders.memberListOrders());
    active = ((list && list.orders) || []).filter((/** @type {any} */ o) => o && (o.status === 'ACTIVE' || o.statusNew === 'ACTIVE'));
    member = active.some((o) => MEMBER_PLAN_IDS.includes(o.planId));
  } catch (e) { member = false; }
  // The member's sign-up date: the start of their current membership.
  let memberSince = null;
  for (const o of active) {
    if (!MEMBER_PLAN_IDS.includes(o.planId)) continue;
    const d = new Date(o.startDate || o._createdDate || o.createdDate || 0);
    if (!isNaN(d.getTime()) && d.getTime() > 0 && (!memberSince || d < memberSince)) memberSince = d;
  }
  return { memberId, admin, member, memberSince, orders: active };
}

// The member's case credits: { all, total, used, left, opened: [caseIds] }.
async function caseCredits(who) {
  let total = 0;
  let all = false;
  for (const o of who.orders || []) {
    for (const k of Object.keys(CASE_PACKS)) {
      const pk = CASE_PACKS[k];
      if (o.planId === pk.planId) { if (pk.all) all = true; else total += pk.credits; }
    }
  }
  /** @type {string[]} */
  let opened = [];
  try {
    const r = await wixData.query(ACCESS).eq('memberId', who.memberId).limit(100).find(OPTS);
    opened = r.items.map((/** @type {any} */ i) => String(i.caseId || ''));
  } catch (e) { opened = []; }
  const used = opened.length;
  return { all, total, used, left: Math.max(0, total - used), opened };
}

// The day a case opens free for this member (Date), or null.
function freeOpenDate(c, who) {
  if (!who.member || !who.memberSince || c.free) return null;
  const order = Number(c.order || 0);
  if (order < FIRST_SCHEDULED_ORDER) return null;
  return new Date(who.memberSince.getTime() + (order - FIRST_SCHEDULED_ORDER) * FREE_EVERY_DAYS * 86400000);
}

async function hasBoughtCase(who, caseId) {
  try { if (await wixData.get(ACCESS, who.memberId + '_' + caseId, OPTS)) return true; } catch (e) { /* none */ }
  const cr = await caseCredits(who);
  return cr.all;
}

async function loadCase(caseId) {
  caseId = String(caseId || '');
  if (!/^[a-z0-9-]+$/.test(caseId)) return null;
  let c = null;
  try { c = await wixData.get(CASES, caseId, OPTS); } catch (e) { return null; }
  // A new case file can be dropped in as a temporary Media Manager file (caseFileUrl).
  // The first time the case opens, its text is copied into the private item and the link cleared.
  if (c && !c.caseText && c.caseFileUrl) {
    try {
      const res = await fetch(c.caseFileUrl, { method: 'get' });
      const text = res.ok ? await res.text() : '';
      if (text.length > 1000) {
        c.caseText = text;
        c.caseFileUrl = '';
        c = await wixData.update(CASES, c, OPTS);
      }
    } catch (e) { console.error('Practice case import failed', e); }
  }
  return c;
}

// Checks who may use this case. Returns { ok, who, c } or { ok:false, reason }.
async function gate(caseId) {
  const who = await whoIsAsking();
  if (!who.memberId) return { ok: false, reason: 'sign-in' };
  const c = await loadCase(caseId);
  if (!c || !c.caseText) return { ok: false, reason: 'not-found' };
  if (who.admin) return { ok: true, who, c };
  if (!PRACTICE_OPEN_TO_MEMBERS) return { ok: false, reason: 'not-open' };
  const freeOn = freeOpenDate(c, who);
  if (!c.free && freeOn && freeOn.getTime() <= Date.now()) return { ok: true, who, c };
  if (c.free ? who.member : await hasBoughtCase(who, c._id)) return { ok: true, who, c };
  if (c.free) return { ok: false, reason: 'members-only' };
  const cr = await caseCredits(who);
  return { ok: false, reason: 'not-bought', credits: cr.left, member: who.member, freeOn: freeOn ? freeOn.toISOString() : '', caseInfo: { id: c._id, title: c.title, clientName: c.clientName || '', intro: c.intro || '', casePageUrl: c.casePageUrl || '' } };
}

function sessionId(memberId, caseId) { return memberId + '_' + caseId; }

async function loadSession(memberId, c) {
  try {
    const s = await wixData.get(SESSIONS, sessionId(memberId, c._id), OPTS);
    if (s) return s;
  } catch (e) { /* new */ }
  return null;
}

function newSession(memberId, c) {
  return {
    _id: sessionId(memberId, c._id), title: c.title || c._id, memberId, caseId: c._id,
    status: 'open', count: 0, pending: false, pendingSince: null, lastError: '',
    // What the member sees.
    shown: [{ who: 'ai', text: c.opening || '' }],
    // What the AI is sent (text only). The first two turns stand for "upload the file, type OK".
    turns: [{ role: 'user', content: 'OK' }, { role: 'assistant', content: c.opening || 'Welcome.' }],
    usage: { replies: 0, input: 0, output: 0, cacheRead: 0, cacheWrite: 0, route: '' },
  };
}

function publicView(s, who, c) {
  return {
    ok: true,
    admin: !!(who && who.admin),
    caseInfo: { id: c._id, title: c.title, clientName: c.clientName || '', intro: c.intro || '', casePageUrl: c.casePageUrl || '' },
    shown: s.shown, count: s.count, limit: MESSAGE_LIMIT, hardLimit: HARD_LIMIT,
    status: s.status, pending: !!s.pending && !stale(s), lastError: s.lastError || '',
  };
}

function stale(s) {
  return !s.pendingSince || (Date.now() - new Date(s.pendingSince).getTime()) > BUSY_MINUTES * 60000;
}

// A note the practice page adds to each message, so the Supervisor knows the count.
function countNote(n) {
  if (n >= MESSAGE_LIMIT) return '\n\n(Practice page: message ' + n + '. The ' + MESSAGE_LIMIT + '-message limit is reached.)';
  if (n >= 80) return '\n\n(Practice page: message ' + n + ' of ' + MESSAGE_LIMIT + '; ' + (MESSAGE_LIMIT - n) + ' left.)';
  return '\n\n(Practice page: message ' + n + ' of ' + MESSAGE_LIMIT + '.)';
}

async function getKey() {
  for (const name of KEY_NAMES) {
    try {
      const raw = await elevate(secrets.getSecretValue)(name);
      const v = typeof raw === 'string' ? raw : raw && raw.value;
      if (v && String(v).trim()) return String(v).trim();
    } catch (e) { /* try the next name */ }
  }
  return '';
}

// One call to Claude. Returns { ok, text, usage, route } or { ok:false, reason }.
async function askClaude(c, turns) {
  const key = await getKey();
  const messages = turns.map((t) => ({ role: t.role, content: t.content }));
  let res, route;
  if (key) {
    route = 'own-key';
    const body = {
      model: MODEL,
      max_tokens: MAX_REPLY_TOKENS,
      system: [{ type: 'text', text: c.caseText, cache_control: { type: 'ephemeral', ttl: '1h' } }],
      cache_control: { type: 'ephemeral', ttl: '1h' },
      output_config: { effort: 'medium' },
      fallbacks: 'default',
      messages,
    };
    res = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'post',
      headers: {
        'content-type': 'application/json',
        'x-api-key': key,
        'anthropic-version': '2023-06-01',
        'anthropic-beta': 'server-side-fallback-2026-07-01',
      },
      body: JSON.stringify(body),
    });
  } else {
    route = 'wix-credits';
    const request = {
      method: 'POST',
      headers: { 'content-type': 'application/json', 'anthropic-version': '2023-06-01' },
      body: JSON.stringify({ model: MODEL, max_tokens: MAX_REPLY_TOKENS, system: c.caseText, messages }),
    };
    const url = 'https://www.wixapis.com/anthropic/v1/messages';
    try { res = await auth.elevate(httpClient.fetchWithAuth)(url, request); }
    catch (e) { res = await httpClient.fetchWithAuth(url, request); }
  }
  const raw = await res.text();
  let data = {};
  try { data = raw ? JSON.parse(raw) : {}; } catch (e) { data = {}; }
  if (!res.ok) {
    console.error('Practice AI error', route, res.status, raw.slice(0, 400));
    return { ok: false, reason: 'ai-error' };
  }
  if (data.stop_reason === 'refusal') return { ok: false, reason: 'refusal' };
  const text = (data.content || []).filter((x) => x && x.type === 'text').map((x) => x.text).join('').trim();
  if (!text) return { ok: false, reason: 'ai-error' };
  console.log('Practice AI usage', route, JSON.stringify(data.usage || {}));
  return { ok: true, text, usage: data.usage || {}, route };
}

// Opens the practice: the member's saved conversation, or the welcome.
async function openView(caseId) {
  const g = await gate(caseId);
  if (!g.ok) return g;
  const s = (await loadSession(g.who.memberId, g.c)) || newSession(g.who.memberId, g.c);
  return publicView(s, g.who, g.c);
}
export const practiceOpen = webMethod(Permissions.Anyone, async (caseId) => openView(caseId));

// Checks back on a reply that took longer than the page could wait.
export const practicePoll = webMethod(Permissions.Anyone, async (caseId) => {
  const g = await gate(caseId);
  if (!g.ok) return g;
  const s = (await loadSession(g.who.memberId, g.c)) || newSession(g.who.memberId, g.c);
  return publicView(s, g.who, g.c);
});

// The member sends one message; the reply is saved and returned.
export const practiceSend = webMethod(Permissions.Anyone, async (caseId, text) => {
  const g = await gate(caseId);
  if (!g.ok) return g;
  text = String(text || '').trim().slice(0, 3000);
  if (!text) return { ok: false, reason: 'empty' };
  let s = await loadSession(g.who.memberId, g.c);
  const fresh = !s;
  if (!s) s = newSession(g.who.memberId, g.c);
  if (s.status === 'closed' || s.count >= HARD_LIMIT) return { ok: false, reason: 'closed' };
  if (s.pending && !stale(s)) return { ok: false, reason: 'busy' };

  const n = s.count + 1;
  s.count = n;
  s.shown.push({ who: 'student', text });
  s.turns.push({ role: 'user', content: text + countNote(n) });
  s.pending = true;
  s.pendingSince = new Date();
  s.lastError = '';
  s = fresh ? await wixData.insert(SESSIONS, s, OPTS) : await wixData.update(SESSIONS, s, OPTS);

  let r;
  try { r = await askClaude(g.c, s.turns); } catch (e) { console.error('Practice AI call failed', e); r = { ok: false, reason: 'ai-error' }; }

  if (!r.ok) {
    // Take the message back, so the member can send it again.
    s.count = n - 1;
    s.shown.pop();
    s.turns.pop();
    s.pending = false;
    s.lastError = r.reason;
    await wixData.update(SESSIONS, s, OPTS);
    return { ok: false, reason: r.reason, text };
  }
  s.shown.push({ who: 'ai', text: r.text });
  s.turns.push({ role: 'assistant', content: r.text });
  s.pending = false;
  const u = s.usage || {};
  u.replies = (u.replies || 0) + 1;
  u.input = (u.input || 0) + (r.usage.input_tokens || 0);
  u.output = (u.output || 0) + (r.usage.output_tokens || 0);
  u.cacheRead = (u.cacheRead || 0) + (r.usage.cache_read_input_tokens || 0);
  u.cacheWrite = (u.cacheWrite || 0) + (r.usage.cache_creation_input_tokens || 0);
  u.route = r.route;
  s.usage = u;
  if (/\(c\) Dr\. Brian Campbell/.test(r.text)) s.status = 'finished';
  if (s.count >= HARD_LIMIT) s.status = 'closed';
  await wixData.update(SESSIONS, s, OPTS);
  return publicView(s, g.who, g.c);
});

// Owner only: clears a practice so it can be run again (for testing, or a second try for a student).
export const practiceReset = webMethod(Permissions.Anyone, async (caseId, memberId) => {
  const g = await gate(caseId);
  if (!g.ok || !g.who.admin) return { ok: false, reason: 'owner-only' };
  const target = memberId ? String(memberId) : g.who.memberId;
  try { await wixData.remove(SESSIONS, sessionId(target, g.c._id), OPTS); } catch (e) { /* nothing saved */ }
  const s = newSession(g.who.memberId, g.c);
  return publicView(s, g.who, g.c);
});

// The member spends one case credit to open a case they chose.
export const practiceUnlock = webMethod(Permissions.Anyone, async (caseId) => {
  const who = await whoIsAsking();
  if (!who.memberId) return { ok: false, reason: 'sign-in' };
  const c = await loadCase(caseId);
  if (!c || !c.caseText) return { ok: false, reason: 'not-found' };
  const freeOn = freeOpenDate(c, who);
  if (c.free || who.admin || (freeOn && freeOn.getTime() <= Date.now()) || await hasBoughtCase(who, c._id)) return openView(caseId);
  const cr = await caseCredits(who);
  if (cr.left < 1) return { ok: false, reason: 'no-credits', credits: 0 };
  try {
    await wixData.insert(ACCESS, { _id: who.memberId + '_' + c._id, memberId: who.memberId, caseId: c._id, source: 'credit', openedOn: new Date() }, OPTS);
  } catch (e) { /* already opened */ }
  return openView(caseId);
});

// Before a purchase: only active Counselors' Room members (or the owner) can buy a case pack.
export const practiceBuyCheck = webMethod(Permissions.Anyone, async (pack) => {
  const pk = CASE_PACKS[String(pack || '')];
  if (!pk) return { ok: false, reason: 'error' };
  const who = await whoIsAsking();
  if (!who.memberId) return { ok: false, reason: 'sign-in' };
  if (!who.admin && !who.member) return { ok: false, reason: 'members-only' };
  if (pk.all) {
    const cr = await caseCredits(who);
    if (cr.all) return { ok: false, reason: 'have-all' };
  }
  return { ok: true, planId: pk.planId };
});

// What the member has: credits left and whether they hold all 20 cases.
export const practiceMyCases = webMethod(Permissions.Anyone, async () => {
  const who = await whoIsAsking();
  if (!who.memberId) return { ok: false, reason: 'sign-in' };
  const cr = await caseCredits(who);
  return {
    ok: true, member: who.member || who.admin, admin: who.admin, all: cr.all, left: cr.left, opened: cr.opened,
    memberSince: who.member && who.memberSince ? who.memberSince.toISOString() : '',
    freeEveryDays: FREE_EVERY_DAYS, firstScheduledOrder: FIRST_SCHEDULED_ORDER,
  };
});
