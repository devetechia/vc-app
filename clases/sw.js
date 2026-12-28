// Service Worker - Academia Bíblica
const CACHE_NAME = 'academia-biblica-v3';
const PRECACHE_ASSETS = [
    '/',
    '/index.html',
    '/predicaciones.html',
    '/estudio.html',
    '/notas.html',
    '/tests.html',
    '/styles.css',
    '/script.js',
    '/instalar.js',
    '/manifest.json',
    '/logos/app-icono-192.png'
];

self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then((cache) => cache.addAll(PRECACHE_ASSETS))
            .then(() => self.skipWaiting())
    );
});

self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((keys) => {
            return Promise.all(
                keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key))
            );
        }).then(() => self.clients.claim())
    );
});

// Primero la red, para ver siempre la versión publicada; la copia guardada solo sin conexión
self.addEventListener('fetch', (event) => {
    const url = new URL(event.request.url);

    // Solo ficheros propios: la API, YouTube y Supabase van directos a la red
    if (event.request.method !== 'GET' || url.origin !== self.location.origin || url.pathname.startsWith('/api/')) {
        return;
    }

    event.respondWith(
        fetch(event.request).then((networkResponse) => {
            if (networkResponse.status === 200) {
                const copia = networkResponse.clone();
                event.waitUntil(caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copia)));
            }
            return networkResponse;
        }).catch(async () => {
            const guardada = await caches.match(event.request)
                || await caches.match(event.request, { ignoreSearch: true });
            if (guardada) return guardada;
            if (event.request.mode === 'navigate') return caches.match('/index.html');
            return Response.error();
        })
    );
});
