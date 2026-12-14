// Cue Tap member screen.
const $ = id => document.getElementById(id);
const show = (id, on = true) => $(id).classList.toggle('hidden', !on);
const isIOS = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
const standalone = window.matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
const tz = Intl.DateTimeFormat().resolvedOptions().timeZone;
let token = localStorage.getItem('cuetap.token');
let config = null, state = null, claimTimer = null;

function rand() { const a = crypto.getRandomValues(new Uint8Array(24)); return btoa(String.fromCharCode(...a)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
function fromB64u(s) { const b = atob(s.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((s.length + 3) % 4)); return Uint8Array.from(b, c => c.charCodeAt(0)); }

async function call(path, body) {
  const r = await fetch(path, {
    method: body === undefined ? 'GET' : 'POST',
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const d = await r.json().catch(() => ({}));
  if (r.status === 401) { signedOut(); throw new Error('signed_out'); }
  return { ok: r.ok, status: r.status, ...d };
}

async function saveTokenForWorker() {
  try { const c = await caches.open('cuetap'); await c.put('/__token', new Response(token || '')); } catch {}
}

function signedOut() {
  token = null; localStorage.removeItem('cuetap.token');
  saveTokenForWorker();
  show('app', false); show(config && !config.signInReady ? 'preview' : 'signed-out');
}

function fillSelects() {
  for (const n of [1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 30, 45, 60, 90, 120]) $('everyMin').add(new Option(n === 1 ? '1 minute' : `${n} minutes`, n));
  for (const n of [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 30]) $('perHour').add(new Option(n === 1 ? 'once an hour' : `${n} times an hour`, n));
  $('everyMin').value = '7'; $('perHour').value = '4';
  $('tznote').textContent = `Times are in your time zone (${tz.replace(/_/g, ' ')}).`;
}

function mode() { return document.querySelector('input[name=mode]:checked').value; }
function onMode() { show('fixed-box', mode() === 'fixed'); show('random-box', mode() === 'random'); dirty(); }

function formSettings() {
  return { words: $('words').value.trim() || 'Let go … Let God', mode: mode(), everyMin: +$('everyMin').value,
    perHour: +$('perHour').value, start: $('start').value, end: $('end').value, tz };
}
function putForm(s) {
  if (!s) return;
  $('words').value = s.words; document.querySelector(`input[name=mode][value=${s.mode}]`).checked = true;
  $('everyMin').value = String(s.everyMin); $('perHour').value = String(s.perHour);
  $('start').value = s.start; $('end').value = s.end; onMode();
}
function dirty() { if (state?.running) show('savebtn'); }

function fmtTime(ms) { return new Date(ms).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }); }

function render() {
  show('signed-out', false); show('preview', false); show('app');
  $('hello').textContent = state.preview ? 'Preview copy.' : state.name ? `Signed in as ${state.name}.` : 'Signed in.';
  const msg = { membership_ended: 'Your Counselors\' Room membership has ended, so Cue Tap has stopped.',
    subscription_gone: 'This phone stopped accepting taps. Tap Start to turn them back on.' }[state.status];
  $('app-msg').textContent = msg || ''; show('app-msg', !!msg);
  const st = $('status');
  if (state.running) {
    st.className = 'status on';
    st.innerHTML = state.nextAt ? `Cue Tap is <strong>on</strong>. Next tap about ${fmtTime(state.nextAt)}.` : 'Cue Tap is <strong>on</strong>.';
  } else { st.className = 'status off'; st.innerHTML = 'Cue Tap is <strong>off</strong>.'; }
  show('startbtn', !state.running); show('stopbtn', state.running); show('savebtn', false);
}

async function refresh() {
  const d = await call('/api/me');
  if (!d.ok) return;
  state = d; putForm(d.settings); render();
}

async function subscribe() {
  if (!('Notification' in window) || !('PushManager' in window)) throw new Error('This phone or browser cannot receive taps.');
  const perm = await Notification.requestPermission();
  if (perm !== 'granted') throw new Error('Taps need permission to send notifications. Please allow notifications for Cue Tap in your phone\'s settings, then tap Start again.');
  const reg = await navigator.serviceWorker.ready;
  let sub = await reg.pushManager.getSubscription();
  if (!sub) sub = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: fromB64u(config.vapidPublicKey) });
  return sub.toJSON();
}

async function busy(btn, fn) {
  const label = btn.textContent; btn.disabled = true; btn.textContent = 'Please wait…';
  show('app-msg', false);
  try { await fn(); } catch (e) {
    if (e.message !== 'signed_out') { $('app-msg').textContent = e.message; show('app-msg'); }
  } finally { btn.disabled = false; btn.textContent = label; }
}

function errorText(d) {
  if (d.messages) return d.messages.join(' ');
  if (d.error === 'membership_ended') return 'Your Counselors\' Room membership has ended, so Cue Tap can\'t start.';
  return 'Something went wrong. Please try again.';
}

async function start() {
  const subscription = await subscribe();
  const d = await call('/api/settings', { settings: formSettings(), subscription, running: true });
  if (!d.ok) throw new Error(errorText(d));
  state = d; render();
}
async function save() {
  const d = await call('/api/settings', { settings: formSettings() });
  if (!d.ok) throw new Error(errorText(d));
  state = d; render();
}
async function stop() {
  const d = await call('/api/settings', { running: false });
  if (!d.ok) throw new Error(errorText(d));
  state = d; render();
}
async function testTap() {
  if (!state?.subscribed) { await call('/api/settings', { settings: formSettings(), subscription: await subscribe() }); }
  const d = await call('/api/test', {});
  if (!d.ok) throw new Error('The test tap could not be sent. Please tap Start, allow notifications, and try again.');
  $('app-msg').textContent = ''; show('app-msg', false);
}

async function beginPreview() {
  const d = await call('/api/preview', {});
  if (!d.ok || !d.token) {
    $('preview-msg').textContent = d.error === 'preview_full' ? 'The preview is already in use on the most phones it allows.' : 'The preview is closed. Please use the Counselors\' Room to sign in.';
    show('preview-msg'); return;
  }
  token = d.token; localStorage.setItem('cuetap.token', token); saveTokenForWorker();
  await refresh();
}

async function signIn() {
  const linkId = rand();
  localStorage.setItem('cuetap.linkId', linkId);
  const d = await call('/api/login', { linkId });
  if (!d.ok || !d.url) { $('signin-msg').textContent = 'Sign-in is not available right now. Please try again later.'; show('signin-msg'); return; }
  show('signin-wait'); waitForClaim();
  location.href = d.url;
}

// When sign-in finishes in a separate window (common on iPhone), pick it up here.
function waitForClaim() {
  clearInterval(claimTimer);
  const until = Date.now() + 15 * 60_000;
  const tryClaim = async () => {
    const linkId = localStorage.getItem('cuetap.linkId');
    if (!linkId || Date.now() > until || token) return clearInterval(claimTimer);
    const r = await fetch('/api/claim', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ linkId }) });
    if (!r.ok) return;
    const d = await r.json();
    localStorage.removeItem('cuetap.linkId'); clearInterval(claimTimer);
    if (d.error === 'not_member') { $('signin-msg').textContent = 'We could not find an active Counselors\' Room membership on that account. Cue Tap is included with membership.'; show('signin-msg'); show('signin-wait', false); return; }
    token = d.token; localStorage.setItem('cuetap.token', token); saveTokenForWorker();
    await refresh();
  };
  claimTimer = setInterval(tryClaim, 3000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) tryClaim(); });
  tryClaim();
}

async function main() {
  fillSelects();
  for (const r of document.querySelectorAll('input[name=mode]')) r.addEventListener('change', onMode);
  for (const id of ['words', 'everyMin', 'perHour', 'start', 'end']) $(id).addEventListener('input', dirty);
  $('signin').onclick = () => signIn();
  $('previewbtn').onclick = () => beginPreview();
  $('startbtn').onclick = e => busy(e.target, start);
  $('savebtn').onclick = e => busy(e.target, save);
  $('stopbtn').onclick = e => busy(e.target, stop);
  $('testbtn').onclick = e => busy(e.target, testTap);
  $('signout').onclick = async () => { if (state?.running && !confirm('Signing out stops your taps on this phone. Sign out?')) return; await call('/api/signout', {}).catch(() => {}); signedOut(); };

  if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js');
  show('loading', false);

  if (isIOS && !standalone) { show('ios-install'); return; }
  if (!('serviceWorker' in navigator) || !('PushManager' in window)) {
    $('unsupported-why').textContent = isIOS
      ? 'Your iPhone needs iOS 16.4 or newer. You can check in Settings › General › About.'
      : 'Please open this page in Google Chrome.';
    show('unsupported'); return;
  }
  config = await (await fetch('/api/config')).json();
  if (!token && !config.signInReady) { show('preview'); return; }
  if (!token) {
    show('signed-out');
    if (localStorage.getItem('cuetap.linkId')) { show('signin-wait'); waitForClaim(); }
    return;
  }
  saveTokenForWorker();
  await refresh().catch(() => {});
  // Keep the push subscription current each time the app opens.
  if (state?.running && Notification.permission === 'granted') {
    try { await call('/api/settings', { subscription: await subscribe() }); } catch {}
  }
}
main();
