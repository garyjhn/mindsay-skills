#!/usr/bin/env python3
"""Download the brand assets a probe found (logo, hero image, woff2 fonts) into a folder, then print the `assets` list for the brief.

    python3 scripts/fetch_assets.py assets.json out/assets/     # assets.json: [{"stem","url","kind","name"}]

Only images and woff2 are kept (type checked, 5 MB / 500 KB caps); nothing is executed. A 403 (bot wall) is reported: fetch that file in
Chrome (right-click save) or ask the user for it, never bypass the wall.
"""
import json, os, sys, urllib.request, mimetypes

CAP = {"font": 500 * 1024, "image": 5 * 1024 * 1024, "icon": 5 * 1024 * 1024}
EXT = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp", "image/gif": ".gif", "image/svg+xml": ".svg", "font/woff2": ".woff2", "application/font-woff2": ".woff2", "application/octet-stream": ""}

if len(sys.argv) < 3:
    sys.exit(__doc__)
try:
    items = json.load(open(sys.argv[1]))
except OSError:
    sys.exit("Liste introuvable : %s. Format : [{\"stem\",\"url\",\"kind\",\"name\"}] (voir references/marque.md)." % sys.argv[1])
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
done = []
for it in items:
    try:
        req = urllib.request.Request(it["url"], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=40) as r:
            ctype = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            data = r.read(CAP[it.get("kind", "image")] + 1)
        if len(data) > CAP[it.get("kind", "image")]:
            print("TOO BIG", it["stem"]); continue
        ext = EXT.get(ctype) or os.path.splitext(it["url"].split("?")[0])[1] or ".bin"
        if it.get("kind") == "font":
            if not (data[:4] == b"wOF2"):
                print("NOT WOFF2", it["stem"], ctype); continue
            ext = ".woff2"
        elif not ctype.startswith("image/") and not (data[:4] in (b"\x89PNG", b"\xff\xd8\xff\xe0", b"\xff\xd8\xff\xe1") or data[:4] == b"RIFF"):
            print("NOT AN IMAGE", it["stem"], ctype); continue
        path = os.path.join(out, it["stem"] + ext)
        open(path, "wb").write(data)
        done.append({"stem": it["stem"], "path": path, "kind": it.get("kind", "image"), "name": it.get("name", it["stem"])})
        print("ok", it["stem"], len(data), "bytes")
    except Exception as e:
        print("FAILED", it["stem"], str(e)[:80], "(bot wall? save the file by hand)")
json.dump(done, open(os.path.join(out, "assets.json"), "w"), indent=1, ensure_ascii=False)
print("assets ->", os.path.join(out, "assets.json"))
