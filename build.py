#!/usr/bin/env python3
"""Build the standalone website in docs/ (served by GitHub Pages) from index.html.

Fills in the page list from art/pages.json and adds the Home Screen manifest, icons
and offline service worker. The coloring pages themselves (docs/pages, docs/thumbs)
come from tools/make_pages.py. Run this after editing index.html or the page list.
"""
import hashlib
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent
SITE = ROOT / "docs"
SITE.mkdir(exist_ok=True)

art = json.loads((ROOT / "art" / "pages.json").read_text())
pages = [{"id": p["id"], "shelf": p["shelf"], "name": p["name"],
          "url": f"pages/{p['id']}.png", "thumb": f"thumbs/{p['id']}.png",
          **{k: p[k] for k in ("gap", "join") if k in p}} for p in art["pages"]]
for p in pages:
    for k in ("url", "thumb"):
        if not (SITE / p[k]).exists():
            raise SystemExit(f"missing {p[k]}: run tools/make_pages.py")

html = (ROOT / "index.html").read_text()
html = html.replace("/*PAGES*/[]", json.dumps(pages)).replace("/*SHELVES*/[]", json.dumps(art["shelves"]))
(SITE / "index.html").write_text(html)

for size, name in [(180, "apple-touch-icon.png"), (192, "icon-192.png"), (512, "icon-512.png")]:
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), str(ROOT / "icon.svg"), "-o", str(SITE / name)], check=True)

(SITE / "manifest.webmanifest").write_text(json.dumps({
    "name": "Coloring Book",
    "short_name": "Coloring",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "orientation": "any",
    "background_color": "#eef6ff",
    "theme_color": "#eef6ff",
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
    ],
}, indent=2))

files = ["./", "index.html", "manifest.webmanifest", "apple-touch-icon.png", "icon-192.png", "icon-512.png", "fonts/baloo2-latin.woff2"]
files += [p["url"] for p in pages] + [p["thumb"] for p in pages]
# Cache name changes whenever the app or any page changes, so iPads pick up new versions.
h = hashlib.sha256(html.encode())
for p in pages:
    h.update((SITE / p["url"]).read_bytes())
version = h.hexdigest()[:10]
(SITE / "sw.js").write_text(f"""const CACHE = "coloring-{version}";
const FILES = {json.dumps(files)};
self.addEventListener("install", (e) => {{
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting()));
}});
self.addEventListener("activate", (e) => {{
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
}});
// Online: fetch fresh copies (and refresh the cache). Offline: serve the cached app.
// "no-cache" makes the browser check with the server instead of reusing GitHub's
// 10-minute HTTP cache, so updates appear on the next online launch.
self.addEventListener("fetch", (e) => {{
  if (e.request.method !== "GET") return;
  const sameOrigin = new URL(e.request.url).origin === location.origin;
  e.respondWith(
    fetch(sameOrigin ? new Request(e.request.url, {{ cache: "no-cache" }}) : e.request).then((res) => {{
      if (res.ok && sameOrigin) {{
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(e.request, copy));
      }}
      return res;
    }}).catch(() => caches.match(e.request, {{ ignoreSearch: true }}).then((r) => r || caches.match("index.html")))
  );
}});
""")
(SITE / ".nojekyll").write_text("")
print(f"Built {SITE} ({len(pages)} pages, cache {version})")
