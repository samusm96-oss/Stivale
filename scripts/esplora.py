#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura): elezioni e Parlamento."""
import re, urllib.parse, urllib.request

UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
E = "https://elezionistorico.interno.gov.it/daithome/documenti/opendata/catalogoagid/"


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


h = get("https://elezionistorico.interno.gov.it/eligendo/opendata.php", show=False).decode("utf-8", "replace")
ds = re.findall(r'\[ "catalogoagid", "[^"]*", "([^"]+)"', h)
print(len(ds), ds)
for f in ["Camera_Italia_LivComune.csv", "elenco-collegi-comuni-camera.csv", "camera2022_candidatilista.csv"]:
    b = get(E + f, show=False)
    if b:
        t = b.decode("utf-8", "replace").splitlines()
        print("  righe", len(t)); print("  " + "\n  ".join(t[:4]))
S = "https://dati.senato.it/sparql?"
q = lambda x: get(S + urllib.parse.urlencode({"query": "PREFIX osr: <http://dati.senato.it/osr/> " + x, "format": "text/csv"}), n=1500)
q("SELECT ?p (COUNT(*) AS ?n) WHERE { ?s a osr:Senatore; osr:afferisce ?a. ?a ?p ?o } GROUP BY ?p")
q("SELECT ?p (COUNT(*) AS ?n) WHERE { ?s a osr:Senatore; osr:mandato ?a. ?a ?p ?o } GROUP BY ?p")
q("SELECT ?a ?p ?o WHERE { ?s a osr:Senatore; osr:afferisce ?a. ?a ?p ?o } LIMIT 12")
