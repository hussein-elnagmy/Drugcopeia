const CACHE_NAME = 'dawaya-shell-v209';
const APP_SHELL = ['./', './index.html', './styles.css?v=209', './boot-theme.js?v=209', './sw-register.js?v=209', './generated/privacy-config.js?v=209', './net.js?v=209', './core.js?v=209', './lab-tests.js?v=209', './clinical-tools.js?v=209', './reading.js?v=209', './news.js?v=209', './news.json?v=209', './app.js?v=209', './alt-map.js?v=209', './same-spec.js?v=209', './features.js?v=209', './assets/data/pregnancy-safety.json', './ai/text.js?v=209', './ai/search-index.js?v=209', './ai/safety.js?v=209', './ai/retrieval.js?v=209', './ai/llm-bridge.js?v=209', './ai/wasm-bridge.js?v=209', './ai/model-manager.js?v=209', './ai/pipeline.js?v=209', './ai/secure-history.js?v=209', './ai/photo-ask.js?v=209', './ai/chat-ui.js?v=209', './assets/ai/model-config.json', './assets/ai/policy-config.json', './assets/ai/messages-ar.json', './assets/ai/messages-en.json', './assets/ai/dataset-meta.json', './assets/ai/knowledge-index.json?v=209', './assets/ai/prompts/system-ar.txt', './assets/ai/prompts/system-en.txt', './assets/ai/prompts/chat-ar.txt', './assets/ai/prompts/chat-en.txt', './assets/ai/prompts/classifier.txt', './manifest.webmanifest', './assets/red-crescent-rx-96.png', './assets/red-crescent-rx-192.png', './assets/red-crescent-rx-512.png', './assets/red-crescent-rx-dark-96.png', './assets/red-crescent-rx-dark-192.png','./assets/red-crescent-rx-dark-512.png', './assets/barcode-index.json', './assets/lab-tests-content.json', './assets/conditions.json', './assets/monographs.json', './assets/renal-hepatic-reviewed.json', './assets/egyptian-drugs.json?v=209', './assets/dawaya-mark.svg', './assets/apple-touch-icon.png', './assets/fonts/ibm-plex-sans-arabic-arabic-400.woff2', './assets/fonts/ibm-plex-sans-arabic-arabic-500.woff2', './assets/fonts/ibm-plex-sans-arabic-arabic-600.woff2', './assets/fonts/ibm-plex-sans-arabic-arabic-700.woff2', './assets/fonts/ibm-plex-sans-arabic-latin-400.woff2', './assets/fonts/ibm-plex-sans-arabic-latin-500.woff2', './assets/fonts/ibm-plex-sans-arabic-latin-600.woff2', './assets/fonts/ibm-plex-sans-arabic-latin-700.woff2'];

const CORE_SHELL = APP_SHELL.slice(0, 10);
const DATA_FILES = APP_SHELL.slice(10);

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE_NAME);
    // Stage 1: the core shell must install atomically — if it fails, the
    // worker must not activate at all.
    await cache.addAll(CORE_SHELL);
    // Stage 2: data files one by one; a single bad file no longer kills the
    // whole install, it is just skipped and re-fetched on demand.
    for (const url of DATA_FILES) {
      try { await cache.add(url); } catch (_) {}
    }
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => key.startsWith('dawaya-shell-') && key !== CACHE_NAME).map(key => caches.delete(key)))));
  self.clients.claim();
});

// Only the app's own static files are cached. A request that carries a query
// string other than the asset revision (a search, a lookup, anything that could
// describe what the reader is doing) is never written to disk.
function isShellAsset(url) {
  if (url.origin !== self.location.origin) return false;
  return url.search === '' || /^\?v=\d+$/.test(url.search);
}

self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  if (!isShellAsset(url) || event.request.method !== 'GET') return;
  event.respondWith(caches.match(event.request).then(cached => cached || fetch(event.request).then(response => {
    if (response.status === 200 && response.type === 'basic') {
      const copy = response.clone();
      caches.open(CACHE_NAME).then(cache => cache.put(event.request, copy));
    }
    return response;
  }).catch(async () => {
    /* r207: the app fetches data files with or without ?v=, while the install step caches one spelling. Offline, fall back to the same file ignoring the query so the first offline open works. */
    const loose = await caches.match(event.request, { ignoreSearch: true });
    if (loose) return loose;
    return event.request.mode === 'navigate' ? ((await caches.match('./index.html')) || (await caches.match('./'))) : Response.error();
  })));
});
