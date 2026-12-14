// Calls to Wix: member sign-in (Wix login page, OAuth with PKCE) and membership check.
import { b64u } from './push.js';

let WIX = 'https://www.wixapis.com';
export function setWixBase(b) { if (b) WIX = b; }

async function wixFetch(path, init, fetchImpl = fetch) {
  const res = await fetchImpl(WIX + path, init);
  let body = null;
  try { body = await res.json(); } catch { /* empty */ }
  return { status: res.status, ok: res.ok, body };
}

export async function pkce() {
  const verifier = b64u(crypto.getRandomValues(new Uint8Array(32)));
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(verifier));
  return { verifier, challenge: b64u(digest) };
}

export async function loginUrl({ clientId, redirectUri, challenge, state, fetchImpl }) {
  const tok = await wixFetch('/oauth2/token', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ clientId, grantType: 'anonymous' }),
  }, fetchImpl);
  if (!tok.ok) throw new Error(`visitor token ${tok.status}`);
  const r = await wixFetch('/_api/redirects-api/v1/redirect-session', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', authorization: tok.body.access_token },
    body: JSON.stringify({
      auth: { authRequest: {
        redirectUri, clientId, codeChallenge: challenge, codeChallengeMethod: 'S256',
        responseMode: 'fragment', responseType: 'code', scope: 'offline_access', state,
      } },
    }),
  }, fetchImpl);
  if (!r.ok || !r.body?.redirectSession?.fullUrl) throw new Error(`redirect session ${r.status}`);
  return r.body.redirectSession.fullUrl;
}

export async function exchangeCode({ clientId, redirectUri, code, verifier, fetchImpl }) {
  const r = await wixFetch('/oauth2/token', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ clientId, grantType: 'authorization_code', redirectUri, code, codeVerifier: verifier }),
  }, fetchImpl);
  if (!r.ok) throw new Error(`code exchange ${r.status} ${r.body?.error || ''}`);
  return { access: r.body.access_token, refresh: r.body.refresh_token };
}

// Returns { access, refresh } or { invalid: true } when Wix says the sign-in is no longer good.
export async function refreshTokens({ clientId, refresh, fetchImpl }) {
  const r = await wixFetch('/oauth2/token', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ clientId, grantType: 'refresh_token', refreshToken: refresh, refresh_token: refresh }),
  }, fetchImpl);
  if (r.status === 400 || r.status === 401 || r.status === 403) return { invalid: true };
  if (!r.ok) throw new Error(`refresh ${r.status}`);
  return { access: r.body.access_token, refresh: r.body.refresh_token || refresh };
}

export async function myMember(access, fetchImpl) {
  const r = await wixFetch('/members/v1/members/my', { headers: { authorization: access } }, fetchImpl);
  if (!r.ok) throw new Error(`member ${r.status}`);
  const m = r.body.member || {};
  const name = m.contact?.firstName || m.profile?.nickname || '';
  return { id: m.id, name };
}

// True when the member has at least one ACTIVE pricing-plan order (optionally limited to planIds).
export async function hasActivePlan(access, planIds = [], fetchImpl) {
  const r = await wixFetch('/pricing-plans/v2/member/orders?limit=100', { headers: { authorization: access } }, fetchImpl);
  if (!r.ok) throw new Error(`orders ${r.status}`);
  const orders = r.body.orders || [];
  return orders.some(o => o.status === 'ACTIVE' && (planIds.length === 0 || planIds.includes(o.planId)));
}
