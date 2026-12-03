const CACHE = "coloring-13a08c1c3c";
const FILES = ["./", "index.html", "manifest.webmanifest", "apple-touch-icon.png", "icon-192.png", "icon-512.png", "fonts/baloo2-latin.woff2", "pages/340455.png", "pages/274644.png", "pages/313995.png", "pages/184659.png", "pages/308229.png", "pages/314474.png", "pages/184660.png", "pages/333795.png", "pages/293841.png", "pages/273480.png", "pages/271511.png", "pages/312536.png", "pages/314003.png", "pages/312542.png", "pages/253291.png", "pages/335176.png", "pages/172847.png", "pages/348494.png", "pages/263077.png", "pages/263093.png", "pages/137083.png", "pages/260885.png", "pages/277787.png", "pages/256579.png", "pages/263088.png", "pages/67015.png", "pages/288270.png", "pages/187791.png", "pages/308219.png", "pages/316383.png", "pages/328710.png", "pages/257287.png", "pages/323114.png", "pages/323110.png", "pages/17709.png", "pages/334013.png", "pages/288040.png", "pages/201497.png", "pages/229920.png", "pages/23697.png", "pages/23698.png", "pages/331858.png", "pages/353907.png", "pages/307274.png", "pages/337582.png", "thumbs/340455.png", "thumbs/274644.png", "thumbs/313995.png", "thumbs/184659.png", "thumbs/308229.png", "thumbs/314474.png", "thumbs/184660.png", "thumbs/333795.png", "thumbs/293841.png", "thumbs/273480.png", "thumbs/271511.png", "thumbs/312536.png", "thumbs/314003.png", "thumbs/312542.png", "thumbs/253291.png", "thumbs/335176.png", "thumbs/172847.png", "thumbs/348494.png", "thumbs/263077.png", "thumbs/263093.png", "thumbs/137083.png", "thumbs/260885.png", "thumbs/277787.png", "thumbs/256579.png", "thumbs/263088.png", "thumbs/67015.png", "thumbs/288270.png", "thumbs/187791.png", "thumbs/308219.png", "thumbs/316383.png", "thumbs/328710.png", "thumbs/257287.png", "thumbs/323114.png", "thumbs/323110.png", "thumbs/17709.png", "thumbs/334013.png", "thumbs/288040.png", "thumbs/201497.png", "thumbs/229920.png", "thumbs/23697.png", "thumbs/23698.png", "thumbs/331858.png", "thumbs/353907.png", "thumbs/307274.png", "thumbs/337582.png"];
self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
// Online: fetch fresh copies (and refresh the cache). Offline: serve the cached app.
// "no-cache" makes the browser check with the server instead of reusing GitHub's
// 10-minute HTTP cache, so updates appear on the next online launch.
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  const sameOrigin = new URL(e.request.url).origin === location.origin;
  e.respondWith(
    fetch(sameOrigin ? new Request(e.request.url, { cache: "no-cache" }) : e.request).then((res) => {
      if (res.ok && sameOrigin) {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(e.request, copy));
      }
      return res;
    }).catch(() => caches.match(e.request, { ignoreSearch: true }).then((r) => r || caches.match("index.html")))
  );
});
