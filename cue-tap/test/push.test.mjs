import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import { createRequire } from 'node:module'; const ece = createRequire(import.meta.url)('http_ece');
import { encryptPayload, generateVapidKeys, vapidJwt, sendPush, b64u, unb64u } from '../src/push.js';

// Pretend browser subscription
const ua = crypto.createECDH('prime256v1'); ua.generateKeys();
const auth = crypto.randomBytes(16);
const sub = { endpoint: 'https://web.push.apple.com/abc123', keys: { p256dh: b64u(ua.getPublicKey()), auth: b64u(auth) } };

const msg = JSON.stringify({ words: 'Let go … Let God' });
const body = await encryptPayload(sub, msg);
const plain = ece.decrypt(Buffer.from(body), { version: 'aes128gcm', privateKey: ua, authSecret: auth });
assert.equal(plain.toString('utf8'), msg);

// VAPID JWT verifies with the public key
const v = await generateVapidKeys();
const jwt = await vapidJwt(v.privateJwk, 'https://web.push.apple.com', 'https://beliefcounselor.com');
const [h, c, s] = jwt.split('.');
const pub = await crypto.webcrypto.subtle.importKey('raw', unb64u(v.publicKey), { name: 'ECDSA', namedCurve: 'P-256' }, false, ['verify']);
assert.ok(await crypto.webcrypto.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, pub, unb64u(s), new TextEncoder().encode(`${h}.${c}`)));
assert.equal(JSON.parse(Buffer.from(unb64u(c))).aud, 'https://web.push.apple.com');

// sendPush headers and gone handling
let seen;
const cache = new Map();
const r = await sendPush({ subscription: sub, payload: msg, vapid: v, subject: 'https://beliefcounselor.com', jwtCache: cache,
  fetchImpl: async (url, init) => { seen = { url, init }; return { ok: false, status: 410 }; } });
assert.equal(r.gone, true);
assert.match(seen.init.headers.Authorization, /^vapid t=.+, k=/);
assert.equal(seen.init.headers.Urgency, 'high');
assert.equal(cache.size, 1);
console.log('push tests passed');
