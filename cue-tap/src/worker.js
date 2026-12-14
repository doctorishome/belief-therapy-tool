// Cue Tap: MotivAider-style relaxation cues for Belief Counseling members.
// One Durable Object per installed device keeps its own schedule with alarms and sends web push taps.
import { DurableObject } from 'cloudflare:workers';
import { nextCue, inWindow, validateSettings } from './schedule.js';
import { generateVapidKeys, sendPush, b64u } from './push.js';
import { pkce, loginUrl, exchangeCode, refreshTokens, myMember, hasActivePlan, setWixBase } from './wix.js';

const DAY = 86_400_000;
const LOGIN_TTL = 15 * 60_000;
// Before sign-in is switched on (no WIX_CLIENT_ID), the tool runs as a private preview for testing.
// Only a few preview devices are allowed, and they all stop for good once sign-in is switched on.
const PREVIEW_LIMIT = 5;

const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
});

async function sha256(s) {
  return b64u(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)));
}

function planIds(env) {
  return String(env.MEMBER_PLAN_IDS || '').split(',').map(s => s.trim()).filter(Boolean);
}

function registry(env) {
  return env.REGISTRY.get(env.REGISTRY.idFromName('registry'));
}

// ---------------------------------------------------------------- Registry (one for the whole tool)
export class Registry extends DurableObject {
  async vapid() {
    let v = await this.ctx.storage.get('vapid');
    if (!v) {
      v = await generateVapidKeys();
      await this.ctx.storage.put('vapid', v);
    }
    return v;
  }

  async savePending(state, data) {
    await this.cleanup();
    await this.ctx.storage.put(`pending:${state}`, { ...data, at: Date.now() });
  }

  async takePending(state) {
    const k = `pending:${state}`;
    const v = await this.ctx.storage.get(k);
    if (v) await this.ctx.storage.delete(k);
    return v && Date.now() - v.at < LOGIN_TTL ? v : null;
  }

  async saveClaim(linkId, data) {
    await this.ctx.storage.put(`claim:${linkId}`, { ...data, at: Date.now() });
  }

  async takeClaim(linkId) {
    const k = `claim:${linkId}`;
    const v = await this.ctx.storage.get(k);
    if (v) await this.ctx.storage.delete(k);
    return v && Date.now() - v.at < LOGIN_TTL ? v : null;
  }

  // Counts preview devices so a stranger who finds the test address cannot add many.
  async takePreviewSlot() {
    const n = (await this.ctx.storage.get('previewCount')) || 0;
    if (n >= PREVIEW_LIMIT) return false;
    await this.ctx.storage.put('previewCount', n + 1);
    return true;
  }

  async cleanup() {
    const now = Date.now();
    for (const prefix of ['pending:', 'claim:']) {
      const all = await this.ctx.storage.list({ prefix, limit: 500 });
      const old = [...all].filter(([, v]) => now - v.at > LOGIN_TTL).map(([k]) => k);
      if (old.length) await this.ctx.storage.delete(old);
    }
  }
}

// ---------------------------------------------------------------- Device (one per installed app)
export class Device extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.jwtCache = new Map();
  }

  async init({ secretHash, memberId, name, refresh, preview = false }) {
    await this.ctx.storage.put({
      auth: { secretHash, memberId, name, preview }, refresh,
      memberCheckedAt: Date.now(), status: 'ok', running: false,
    });
  }

  async checkSecret(secretHash) {
    const auth = await this.ctx.storage.get('auth');
    if (auth?.preview && this.env.WIX_CLIENT_ID) return false; // preview ended: members must sign in
    return !!auth && auth.secretHash === secretHash;
  }

  async status() {
    const s = await this.ctx.storage.get(['auth', 'settings', 'running', 'sub', 'status']);
    const alarm = await this.ctx.storage.getAlarm();
    return {
      name: s.get('auth')?.name || '',
      preview: !!s.get('auth')?.preview,
      settings: s.get('settings') || null,
      running: !!s.get('running'),
      subscribed: !!s.get('sub'),
      status: s.get('status') || 'ok',
      nextAt: s.get('running') ? alarm : null,
    };
  }

  async update({ settings, subscription, running }) {
    if (settings) await this.ctx.storage.put('settings', settings);
    if (subscription) await this.ctx.storage.put('sub', subscription);
    if (typeof running === 'boolean') {
      const st = await this.ctx.storage.get('status');
      if (running && st === 'membership_ended') return { error: 'membership_ended' };
      await this.ctx.storage.put({ running, status: 'ok' });
    }
    await this.reschedule();
    return this.status();
  }

  async reschedule() {
    const [settings, running, sub] = await Promise.all(['settings', 'running', 'sub'].map(k => this.ctx.storage.get(k)));
    if (running && settings && sub) await this.ctx.storage.setAlarm(nextCue(Date.now(), settings));
    else await this.ctx.storage.deleteAlarm();
  }

  async vapid() {
    let v = await this.ctx.storage.get('vapid');
    if (!v) {
      v = await registry(this.env).vapid();
      await this.ctx.storage.put('vapid', v);
    }
    return v;
  }

  async push(payload) {
    const sub = await this.ctx.storage.get('sub');
    if (!sub) return { ok: false, status: 0 };
    const r = await sendPush({
      subscription: sub, payload: JSON.stringify(payload), vapid: await this.vapid(),
      subject: this.env.VAPID_SUBJECT || 'https://www.beliefcounselor.com', jwtCache: this.jwtCache,
    });
    if (r.gone) {
      await this.ctx.storage.put({ running: false, status: 'subscription_gone' });
      await this.ctx.storage.delete('sub');
    }
    return r;
  }

  async test() {
    const settings = await this.ctx.storage.get('settings');
    return this.push({ t: 'cue', words: settings?.words || 'Let go … Let God' });
  }

  // Returns true while the person still has an active membership.
  async checkMembership() {
    const refresh = await this.ctx.storage.get('refresh');
    try {
      const t = await refreshTokens({ clientId: this.env.WIX_CLIENT_ID, refresh });
      if (t.invalid) return false;
      await this.ctx.storage.put('refresh', t.refresh);
      const ok = await hasActivePlan(t.access, planIds(this.env));
      await this.ctx.storage.put('memberCheckedAt', Date.now());
      return ok;
    } catch (e) {
      // Wix could not be reached: keep tapping and try again later.
      console.log('membership check failed', String(e));
      return true;
    }
  }

  async alarm() {
    setWixBase(this.env.WIX_API_BASE);
    const now = Date.now();
    const [settings, running, checkedAt] = await Promise.all(
      ['settings', 'running', 'memberCheckedAt'].map(k => this.ctx.storage.get(k)));
    if (!running || !settings) return;

    const auth = await this.ctx.storage.get('auth');
    if (auth?.preview && this.env.WIX_CLIENT_ID) {
      await this.ctx.storage.put({ running: false, status: 'preview_ended' });
      await this.push({ t: 'notice', title: 'Cue Tap preview has ended',
        body: 'Open Cue Tap from the Counselors\' Room and sign in to keep using it.' });
      return;
    }

    if (!auth?.preview && now - (checkedAt || 0) > Number(this.env.MEMBER_CHECK_MS || DAY)) {
      const ok = await this.checkMembership();
      if (!ok) {
        await this.ctx.storage.put({ running: false, status: 'membership_ended' });
        await this.push({ t: 'notice', title: 'Cue Tap has stopped',
          body: 'Your Counselors\' Room membership has ended. Renew it on beliefcounselor.com to start Cue Tap again.' });
        return;
      }
    }

    // Allow a little lateness when deciding whether we are still inside the active hours.
    if (inWindow(now - 30_000, settings)) {
      await this.push({ t: 'cue', words: settings.words });
      if (!(await this.ctx.storage.get('running'))) return; // subscription vanished
    }
    await this.ctx.storage.setAlarm(nextCue(now, settings));
  }

  async signOut() {
    await this.ctx.storage.deleteAlarm();
    await this.ctx.storage.deleteAll();
  }
}

// ---------------------------------------------------------------- HTTP routes
async function device(env, req) {
  const m = /^Bearer ([A-Za-z0-9_-]{16,64})\.([A-Za-z0-9_-]{32,128})$/.exec(req.headers.get('Authorization') || '');
  if (!m) return null;
  const stub = env.DEVICE.get(env.DEVICE.idFromName(m[1]));
  return (await stub.checkSecret(await sha256(m[2]))) ? stub : null;
}

async function api(req, env, url) {
  const path = url.pathname;
  const body = req.method === 'POST' ? await req.json().catch(() => ({})) : {};

  if (path === '/api/config') {
    const v = await registry(env).vapid();
    return json({ vapidPublicKey: v.publicKey, signInReady: !!env.WIX_CLIENT_ID });
  }

  if (path === '/api/login' && req.method === 'POST') {
    if (!env.WIX_CLIENT_ID) return json({ error: 'not_configured' }, 503);
    const linkId = String(body.linkId || '');
    if (!/^[A-Za-z0-9_-]{16,64}$/.test(linkId)) return json({ error: 'bad_request' }, 400);
    const { verifier, challenge } = await pkce();
    const state = b64u(crypto.getRandomValues(new Uint8Array(24)));
    const redirectUri = `${url.origin}/callback`;
    await registry(env).savePending(state, { verifier, linkId, redirectUri });
    const loginAt = await loginUrl({ clientId: env.WIX_CLIENT_ID, redirectUri, challenge, state });
    return json({ url: loginAt });
  }

  if (path === '/api/login/finish' && req.method === 'POST') {
    const pending = await registry(env).takePending(String(body.state || ''));
    if (!pending) return json({ error: 'expired' }, 400);
    const tokens = await exchangeCode({ clientId: env.WIX_CLIENT_ID, redirectUri: pending.redirectUri,
      code: String(body.code || ''), verifier: pending.verifier });
    const member = await myMember(tokens.access);
    if (!(await hasActivePlan(tokens.access, planIds(env)))) {
      await registry(env).saveClaim(pending.linkId, { error: 'not_member' });
      return json({ error: 'not_member' }, 403);
    }
    const deviceId = b64u(crypto.getRandomValues(new Uint8Array(16)));
    const secret = b64u(crypto.getRandomValues(new Uint8Array(32)));
    await env.DEVICE.get(env.DEVICE.idFromName(deviceId)).init({
      secretHash: await sha256(secret), memberId: member.id, name: member.name, refresh: tokens.refresh });
    const result = { token: `${deviceId}.${secret}`, name: member.name };
    await registry(env).saveClaim(pending.linkId, result);
    return json({ ok: true, linkId: pending.linkId, ...result });
  }

  if (path === '/api/preview' && req.method === 'POST') {
    if (env.WIX_CLIENT_ID) return json({ error: 'preview_closed' }, 403);
    if (!(await registry(env).takePreviewSlot())) return json({ error: 'preview_full' }, 403);
    const deviceId = b64u(crypto.getRandomValues(new Uint8Array(16)));
    const secret = b64u(crypto.getRandomValues(new Uint8Array(32)));
    await env.DEVICE.get(env.DEVICE.idFromName(deviceId)).init({
      secretHash: await sha256(secret), memberId: '', name: '', refresh: null, preview: true });
    return json({ token: `${deviceId}.${secret}`, name: '' });
  }

  if (path === '/api/claim' && req.method === 'POST') {
    const c = await registry(env).takeClaim(String(body.linkId || ''));
    return c ? json(c) : json({ error: 'not_yet' }, 404);
  }

  const dev = await device(env, req);
  if (!dev) return json({ error: 'signed_out' }, 401);

  if (path === '/api/me') return json(await dev.status());

  if (path === '/api/settings' && req.method === 'POST') {
    const out = {};
    if (body.settings) {
      const { s, errs } = validateSettings(body.settings);
      if (errs.length) return json({ error: 'invalid', messages: errs }, 400);
      out.settings = s;
    }
    if (body.subscription) {
      const sub = body.subscription;
      if (!(sub?.endpoint?.startsWith('https://') || (env.TEST_ALLOW_HTTP_PUSH && sub?.endpoint?.startsWith('http://'))) || !sub?.keys?.p256dh || !sub?.keys?.auth) return json({ error: 'bad_subscription' }, 400);
      out.subscription = { endpoint: sub.endpoint, keys: { p256dh: sub.keys.p256dh, auth: sub.keys.auth } };
    }
    if (typeof body.running === 'boolean') out.running = body.running;
    const r = await dev.update(out);
    return r.error ? json(r, 403) : json(r);
  }

  if (path === '/api/test' && req.method === 'POST') {
    const r = await dev.test();
    return json({ ok: r.ok, status: r.status }, r.ok ? 200 : 502);
  }

  if (path === '/api/signout' && req.method === 'POST') {
    await dev.signOut();
    return json({ ok: true });
  }

  return json({ error: 'not_found' }, 404);
}

export default {
  async fetch(req, env) {
    setWixBase(env.WIX_API_BASE);
    const url = new URL(req.url);
    if (url.pathname.startsWith('/api/')) {
      try {
        return await api(req, env, url);
      } catch (e) {
        console.log('api error', url.pathname, String(e));
        return json({ error: 'server_error' }, 500);
      }
    }
    return env.ASSETS.fetch(req);
  },
};
