// Lemon Queens service worker: offline play. Version v30 (541e0fac).
const CACHE = 'lq-v30-541e0fac';
const FILES = ["./", "fonts/fredoka-latin-ext.woff2", "fonts/fredoka-latin.woff2", "fonts/nunito-latin-ext.woff2", "fonts/nunito-latin.woff2", "icons/icon-180.png", "icons/icon-192.png", "icons/icon-512.png", "icons/lemon-queens-icon.svg", "index.html", "manifest.webmanifest"];
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
// Network first for the page (so updates arrive), cache first for the rest; fall back to cache offline.
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  const page = e.request.mode === 'navigate';
  e.respondWith(page
    ? fetch(e.request).then((r) => { const c = r.clone(); caches.open(CACHE).then((k) => k.put('index.html', c)); return r; }).catch(() => caches.match('index.html'))
    : caches.match(e.request).then((hit) => hit || fetch(e.request)));
});
