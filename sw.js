// obrapp · guarda la app para que funcione sin internet.
// Cada vez que subas una versión nueva a GitHub, cambia VERSION (por ejemplo v2, v3...).
const VERSION = 'obrapp-v1';
const ARCHIVOS = [
  './', 'index.html', 'manifest.json', 'comun/obrapp.js',
  'icons/icon.svg', 'icons/icon-192.png', 'icons/icon-512.png',
  'presupuesto/index.html', 'presupuesto/data/tabulador-cdmx-2026-10.json',
  'presupuesto/lib/xlsx.full.min.js', 'presupuesto/lib/jspdf.umd.min.js', 'presupuesto/lib/jspdf.plugin.autotable.min.js',
  'presupuesto/lib/pdf.min.js', 'presupuesto/lib/pdf.worker.min.js',
  'bitacora/index.html'
];
// Librerías y letras que vienen de internet (se guardan la primera vez que se usan)
const EXTERNOS = ['cdnjs.cloudflare.com', 'fonts.googleapis.com', 'fonts.gstatic.com'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(ARCHIVOS)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== VERSION).map(x => caches.delete(x)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  const propio = url.origin === location.origin, externo = EXTERNOS.includes(url.hostname);
  if (!propio && !externo) return;
  // Páginas: primero internet (para recibir versiones nuevas), si no hay, la copia guardada.
  if (e.request.mode === 'navigate') {
    e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(VERSION).then(x => x.put(e.request, c)); return r; })
      .catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || caches.match('index.html'))));
    return;
  }
  e.respondWith(caches.match(e.request, { ignoreSearch: propio }).then(hit => hit || fetch(e.request).then(r => {
    if (r.ok || r.type === 'opaque') { const c = r.clone(); caches.open(VERSION).then(x => x.put(e.request, c)); }
    return r;
  })));
});
