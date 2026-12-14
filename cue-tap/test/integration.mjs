// Runs against `wrangler dev` with a fake Wix and a fake push service on port 8788.
import http from 'node:http';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const ece = createRequire(import.meta.url)('http_ece');

const APP = 'http://127.0.0.1:8787';
let lastState = null, member = true, pushes = [];
const ua = crypto.createECDH('prime256v1'); ua.generateKeys();
const auth = crypto.randomBytes(16);
const b64u = b => Buffer.from(b).toString('base64url');

const server = http.createServer(async (req, res) => {
  const chunks = []; for await (const c of req) chunks.push(c);
  const body = Buffer.concat(chunks);
  const send = (code, obj) => { res.writeHead(code, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(obj)); };
  if (req.url === '/oauth2/token') {
    const b = JSON.parse(body);
    if (b.grantType === 'anonymous') return send(200, { access_token: 'visitor', refresh_token: 'vr' });
    if (b.grantType === 'authorization_code') { assert.equal(b.code, 'CODE1'); assert.ok(b.codeVerifier); return send(200, { access_token: 'member', refresh_token: 'mr1' }); }
    if (b.grantType === 'refresh_token') return send(200, { access_token: 'member', refresh_token: 'mr2' });
  }
  if (req.url === '/_api/redirects-api/v1/redirect-session') {
    const b = JSON.parse(body); lastState = b.auth.authRequest.state;
    assert.equal(b.auth.authRequest.redirectUri, APP + '/callback');
    return send(200, { redirectSession: { fullUrl: 'https://login.example/x' } });
  }
  if (req.url === '/members/v1/members/my') return send(200, { member: { id: 'm1', contact: { firstName: 'Test' } } });
  if (req.url.startsWith('/pricing-plans/v2/member/orders')) return send(200, { orders: member ? [{ status: 'ACTIVE', planId: 'p1' }] : [{ status: 'ENDED', planId: 'p1' }] });
  if (req.url === '/push') {
    assert.match(req.headers.authorization, /^vapid t=/);
    const plain = ece.decrypt(body, { version: 'aes128gcm', privateKey: ua, authSecret: auth }).toString();
    pushes.push(JSON.parse(plain)); res.writeHead(201); return res.end();
  }
  send(404, {});
});
await new Promise(r => server.listen(8788, '127.0.0.1', r));

const j = async (path, body, token) => {
  const r = await fetch(APP + path, { method: body ? 'POST' : 'GET',
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: body ? JSON.stringify(body) : undefined });
  return { status: r.status, ...(await r.json()) };
};

const cfg = await j('/api/config');
assert.ok(cfg.vapidPublicKey && cfg.signInReady);
assert.equal((await j('/api/me')).status, 401);

const linkId = b64u(crypto.randomBytes(18));
assert.equal((await j('/api/login', { linkId })).url, 'https://login.example/x');
const fin = await j('/api/login/finish', { code: 'CODE1', state: lastState });
assert.ok(fin.ok && fin.token, JSON.stringify(fin));
assert.equal((await j('/api/login/finish', { code: 'CODE1', state: lastState })).error, 'expired'); // single use
const claim = await j('/api/claim', { linkId });
assert.equal(claim.token, fin.token);
assert.equal((await j('/api/claim', { linkId })).status, 404); // single use
const T = fin.token;
assert.equal((await j('/api/me', undefined, T.replace(/.$/, 'x'))).status, 401); // wrong secret

const bad = await j('/api/settings', { settings: { mode: 'fixed', everyMin: 0, start: '08:00', end: '21:00', tz: 'America/New_York' } }, T);
assert.equal(bad.status, 400);

const sub = { endpoint: 'http://127.0.0.1:8788/push', keys: { p256dh: b64u(ua.getPublicKey()), auth: b64u(auth) } };
const on = await j('/api/settings', { settings: { mode: 'fixed', everyMin: 1, start: '00:00', end: '00:00', tz: 'America/New_York', words: 'Let go … Let God' }, subscription: sub, running: true }, T);
assert.equal(on.running, true); assert.ok(on.nextAt > Date.now() + 50_000, String(on.nextAt - Date.now()));
assert.equal(on.name, 'Test');

await j('/api/test', {}, T);
assert.deepEqual(pushes.at(-1), { t: 'cue', words: 'Let go … Let God' });
console.log('sign-in, settings and test tap OK; waiting for the scheduled tap…');

const waitFor = async (fn, ms) => { const end = Date.now() + ms; while (Date.now() < end) { if (fn()) return true; await new Promise(r => setTimeout(r, 1000)); } return false; };
assert.ok(await waitFor(() => pushes.length >= 2, 75_000), 'scheduled tap did not arrive');
console.log('scheduled tap arrived:', JSON.stringify(pushes.at(-1)));

member = false;
assert.ok(await waitFor(() => pushes.some(p => p.t === 'notice'), 75_000), 'membership-ended notice did not arrive');
const after = await j('/api/me', undefined, T);
assert.equal(after.running, false); assert.equal(after.status, 'membership_ended');
assert.equal((await j('/api/settings', { running: true }, T)).error, 'membership_ended');
console.log('membership ended: taps stopped and member told');

await j('/api/signout', {}, T);
assert.equal((await j('/api/me', undefined, T)).status, 401);
console.log('ALL INTEGRATION TESTS PASSED');
server.close();
