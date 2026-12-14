// Cue Tap service worker: shows each tap as a notification.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));

self.addEventListener('push', event => {
  let d = {};
  try { d = event.data ? event.data.json() : {}; } catch {}
  const title = d.t === 'notice' ? (d.title || 'Cue Tap') : (d.words || 'Let go … Let God');
  const options = {
    body: d.t === 'notice' ? (d.body || '') : '',
    icon: '/icons/icon-192.png',
    badge: '/icons/icon-192.png',
    vibrate: [250],
    silent: false,
    data: { t: d.t || 'cue' },
  };
  event.waitUntil((async () => {
    // Clear the last tap first so taps don't pile up on the lock screen.
    for (const n of await self.registration.getNotifications()) n.close();
    await self.registration.showNotification(title, options);
  })());
});

self.addEventListener('notificationclick', event => {
  event.notification.close();
  if (event.notification.data?.t === 'notice') event.waitUntil(self.clients.openWindow('/'));
});

// If the phone replaces the push address, tell the server about the new one.
self.addEventListener('pushsubscriptionchange', event => {
  event.waitUntil((async () => {
    const res = await (await caches.open('cuetap')).match('/__token');
    const token = res && await res.text();
    if (!token) return;
    const cfg = await (await fetch('/api/config')).json();
    const raw = atob(cfg.vapidPublicKey.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((cfg.vapidPublicKey.length + 3) % 4));
    const sub = event.newSubscription || await self.registration.pushManager.subscribe({
      userVisibleOnly: true, applicationServerKey: Uint8Array.from(raw, c => c.charCodeAt(0)) });
    await fetch('/api/settings', { method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      body: JSON.stringify({ subscription: sub.toJSON() }) });
  })());
});
