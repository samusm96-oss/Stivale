#!/usr/bin/env python3
"""Sonda: come si apre la mappa di SpainOS (script della home, parametri di vista iniziale e animazione)."""
import os, re, urllib.request, urllib.parse
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
OUT = "ext/esplora"; os.makedirs(OUT, exist_ok=True)


def get(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r:
            b = r.read(); print("OK", len(b), u[:140]); return b
    except Exception as e:
        print("ERR", u[:140], e)


home = get("https://spainos.com/") or b""
open(f"{OUT}/home.html", "wb").write(home)
h = home.decode("utf-8", "replace")
srcs = set(re.findall(r'<script[^>]+src="([^"]+)"', h)) | set(re.findall(r'(?:href|src)="([^"]+\.js[^"]*)"', h))
srcs |= set(re.findall(r'["\'](/_next/static/[^"\']+\.js|/assets/[^"\']+\.js)["\']', h))
pat = re.compile(r'.{0,260}(flyTo|easeTo|jumpTo|fitBounds|cameraForBounds|setPitch|rotateTo|"?pitch"?\s*:|"?bearing"?\s*:|duration\s*:|intro|curve\s*:|speed\s*:|essential\s*:).{0,260}', re.S)
seen, n = set(), 0
queue = list(srcs)
while queue and n < 80:
    s = queue.pop(0); u = urllib.parse.urljoin("https://spainos.com/", s)
    if u in seen or "spainos.com" not in u: continue
    seen.add(u); b = get(u); n += 1
    if not b: continue
    t = b.decode("utf-8", "replace")
    for m in re.findall(r'["\'](/?_next/static/chunks/[^"\']+\.js|static/chunks/[^"\']+\.js|/assets/[^"\']+\.js)["\']', t):
        queue.append(m if m.startswith("/") else "/_next/" + m if m.startswith("static") else m)
    hits = [m.group(0) for m in pat.finditer(t)]
    if hits and any(k in t for k in ("maplibre", "mapbox", "flyTo", "easeTo")):
        name = re.sub(r"[^A-Za-z0-9._-]", "_", u.split("spainos.com/")[-1])[-120:]
        open(f"{OUT}/{name}", "w").write(t)
        print("  ->", name, len(hits), "occorrenze")
        for x in hits[:40]:
            print("    ", x.replace("\n", " ")[:520])
print("inline:")
for m in pat.finditer(h):
    print("   ", m.group(0).replace("\n", " ")[:520])
