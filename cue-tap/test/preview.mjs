// Preview mode check. Phase "open": run `wrangler dev` with no WIX_CLIENT_ID.
// Phase "closed": run it again with WIX_CLIENT_ID set; the same preview device must be refused.
import fs from 'node:fs';
import http from 'node:http';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const ece = createRequire(import.meta.url)('http_ece');
const APP = 'http://127.0.0.1:8787', SAVE = '/tmp/cuetap-preview.json';
const phase = process.argv[2];
const j = async (path, body, token) => {
  const r = await fetch(APP + path, { method: body ? 'POST' : 'GET',
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: body ? JSON.stringify(body) : undefined });
  return { status: r.status, ...(await r.json()) };
};

if (phase === 'open') {
  const ua = crypto.createECDH('prime256v1'); ua.generateKeys(); const auth = crypto.randomBytes(16);
  const pushes = [];
  const server = http.createServer(async (req, res) => {
    const c = []; for await (const x of req) c.push(x);
    pushes.push(JSON.parse(ece.decrypt(Buffer.concat(c), { version: 'aes128gcm', privateKey: ua, authSecret: auth }).toString()));
    res.writeHead(201); res.end();
  });
  await new Promise(r => server.listen(8788, '127.0.0.1', r));
  const cfg = await j('/api/config');
  assert.equal(cfg.signInReady, false);
  assert.equal((await j('/api/login', { linkId: 'x'.repeat(20) })).status, 503);
  const p = await j('/api/preview', {});
  assert.ok(p.token, JSON.stringify(p));
  const me = await j('/api/me', undefined, p.token);
  assert.equal(me.preview, true);
  const subscription = { endpoint: 'http://127.0.0.1:8788/push', keys: { p256dh: Buffer.from(ua.getPublicKey()).toString('base64url'), auth: auth.toString('base64url') } };
  const settings = { words: 'Be still', mode: 'fixed', everyMin: 1, perHour: 4, start: '00:00', end: '00:00', tz: 'America/New_York' };
  const st = await j('/api/settings', { settings, subscription, running: true }, p.token);
  assert.equal(st.running, true, JSON.stringify(st));
  assert.equal((await j('/api/test', {}, p.token)).ok, true);
  assert.deepEqual(pushes.at(-1), { t: 'cue', words: 'Be still' });
  const before = pushes.length, until = Date.now() + 80_000;
  while (pushes.length === before && Date.now() < until) await new Promise(r => setTimeout(r, 2000));
  assert.ok(pushes.length > before, 'scheduled preview tap arrived');
  // Only a few preview phones are allowed.
  for (let i = 0; i < 4; i++) assert.ok((await j('/api/preview', {})).token);
  assert.equal((await j('/api/preview', {})).error, 'preview_full');
  fs.writeFileSync(SAVE, JSON.stringify({ token: p.token }));
  server.close();
  console.log('PREVIEW OPEN PASSED');
} else {
  const { token } = JSON.parse(fs.readFileSync(SAVE, 'utf8'));
  assert.equal((await j('/api/me', undefined, token)).status, 401);
  assert.equal((await j('/api/preview', {})).error, 'preview_closed');
  console.log('PREVIEW CLOSED PASSED');
}
