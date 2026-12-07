#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura): scuole MIM e Camera."""
import re, urllib.request

UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
M = "https://dati.istruzione.it/opendata/opendata/catalogo/elements1/"


def get(url, n=500, show=True):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
            b = r.read()
            print(f"OK {len(b)}B {r.headers.get('Content-Type')} {url[:160]}")
            if show:
                print("  ", b[:n].decode("utf-8", "replace").replace("\n", " | "))
            return b
    except Exception as e:
        print(f"ERR {url[:160]} -> {e}")


for f in ["SCUANAGRAFESTAT20262720260901.csv", "SCUANAGRAFEPAR20262720260901.csv"]:
    b = get(M + f, show=False)
    if b:
        t = b.decode("utf-8", "replace").splitlines(); print("  righe", len(t)); print("  " + "\n  ".join(t[:3]))
t = get(M + "?area=Studenti", show=False).decode("utf-8", "replace")
ids = sorted(set(re.findall(r'datasetId=([A-Z0-9]+)', t))); print(ids)
for i in ids:
    h = get(M + f"leaf/?area=Studenti&datasetId={i}", show=False)
    if h:
        fs = sorted(set(re.findall(r'[\w]+\.csv', h.decode("utf-8", "replace"))))
        tt = re.search(r"<h[12][^>]*>([^<]+)", h.decode("utf-8", "replace"))
        print("  ", i, tt.group(1).strip() if tt else "", fs[-2:])
for u in ["https://dati.camera.it/", "https://dati.camera.it/sparql", "https://www.camera.it/"]:
    get(u, n=200)
