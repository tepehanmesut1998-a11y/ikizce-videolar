// İnternet varsa hep güncel sayfa, yoksa son kaydedilen açılır.
const K = 'cepte-2', D = ['./', 'veri.js', 'uygulama.js', 'cepte-logo.svg', 'logo.png', 'ikon-192.png', 'ikon.svg'];
self.addEventListener('install', e => e.waitUntil(caches.open(K).then(c => c.addAll(D)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(a => Promise.all(a.filter(k => k.startsWith('cepte-') && k !== K).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || !r.url.startsWith(self.registration.scope)) return;
  e.respondWith((async () => {
    const c = await caches.open(K);
    const eski = () => c.match(r.mode === 'navigate' ? './' : r, { ignoreSearch: true });
    const ag = fetch(r, { cache: 'no-cache' }).then(y => { if (y.ok) c.put(r.mode === 'navigate' ? './' : r, y.clone()); return y; });
    ag.catch(() => {});
    // Zayıf bağlantıda 4 saniyeden fazla bekletme
    const sure = new Promise(b => setTimeout(async () => { const x = await eski(); if (x) b(x); }, 4000));
    try { return await Promise.race([ag, sure]); } catch (h) { return (await eski()) || Response.error(); }
  })());
});
