#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura): scuole MIM e Camera."""
import re, urllib.parse, urllib.request

UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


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


print("== MIM")
for u in ["https://dati.istruzione.it/opendata/opendata/catalogo/elements1/?area=Scuole",
          "https://dati.istruzione.it/opendata/opendata/catalogo/elements1/leaf/?area=Scuole&datasetId=DS0400SCUANAGRAFESTAT",
          "https://dati.istruzione.it/opendata/opendata/catalogo/elements1/leaf/?area=Studenti&datasetId=DS0030ALUCORSOETASTA"]:
    b = get(u, show=False)
    if b:
        t = b.decode("utf-8", "replace")
        print("  ", sorted(set(re.findall(r'[\w/.:-]+\.(?:csv|CSV)', t)))[:20])
        print("  ", sorted(set(re.findall(r'datasetId=([A-Z0-9]+)', t)))[:60])
print("== Camera")
q = "SELECT ?g (COUNT(*) AS ?n) WHERE {?s a <http://dati.camera.it/ocd/deputato>} LIMIT 1"
for u in ["https://dati.camera.it/sparql?" + urllib.parse.urlencode({"query": q, "format": "text/csv"}),
          "https://dati.camera.it/sparql?" + urllib.parse.urlencode({"query": q, "format": "application/sparql-results+json"}),
          "https://dati.camera.it/ocd-sparql/?" + urllib.parse.urlencode({"query": q, "format": "text/csv"}),
          "https://dati.camera.it/it/linked-data.html"]:
    get(u, n=300)
