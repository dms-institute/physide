const cacheName = "physide-flight-v1";
const files = [
  "./",
  "index.html",
  "fly.css",
  "flight.mjs",
  "fly.mjs",
  "three.mjs",
  "flight.svg",
  "app.webmanifest",
  "/static/fonts/IBMPlexSans-Regular.ttf",
];
const urls = new Set(
  files.map((path) => new URL(path, self.location.href).href),
);
self.addEventListener("install", (e) =>
  e.waitUntil(caches.open(cacheName).then((cache) => cache.addAll(files))),
);
self.addEventListener("activate", (e) =>
  e.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((k) => k.startsWith("physide-flight-") && k !== cacheName)
            .map((k) => caches.delete(k)),
        ),
      ),
  ),
);
self.addEventListener("fetch", (e) => {
  if (e.request.method === "GET" && urls.has(e.request.url)) {
    e.respondWith(
      fetch(e.request).catch(() =>
        caches.open(cacheName).then((cache) => cache.match(e.request)),
      ),
    );
  }
});
