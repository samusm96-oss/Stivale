#!/usr/bin/env python3
"""Sonde: dataset Camera (zip di triple) raggiungibili da GitHub?"""
import io, re, urllib.request, zipfile
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def get(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180) as r:
            b = r.read(); print("OK", len(b), r.headers.get("Content-Type"), u); return b
    except Exception as e:
        print("ERR", u, e)


for ds in ["5322", "5320", "5319"]:
    h = get(f"https://dati.camera.it/dataset/{ds}")
    if not h:
        continue
    t = h.decode("utf-8", "replace")
    tt = re.search(r"<h1[^>]*>\s*([^<]+)", t)
    hr = sorted(set(re.findall(r'href="([^"]+)"', t)))
    print("   link:", [x for x in hr if re.search(r"resource|zip|download|files|\.rdf|\.ttl", x)][:12])
    zs = ["https://dati.camera.it" + x if x.startswith("/") else x for x in hr if re.search(r"\.zip|download", x)]
    print("  ", ds, tt.group(1).strip() if tt else "", zs[:3])
    if zs and re.search(r"Deputat|Gruppi|Parliamentary groups|Deputies", tt.group(1) if tt else ""):
        b = get(zs[0])
        if b:
            z = zipfile.ZipFile(io.BytesIO(b))
            for n in z.namelist()[:5]:
                print("    ", n, z.getinfo(n).file_size)
                print("    ", z.read(n)[:800].decode("utf-8", "replace").replace("\n", " | "))
