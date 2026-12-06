#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura): elezioni e Parlamento."""
import re, time, urllib.parse, urllib.request

UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def get(url, n=500, show=True, h=None):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=dict(UA, **(h or {}))), timeout=120) as r:
            b = r.read()
            print(f"OK {len(b)}B {r.headers.get('Content-Type')} {url[:160]}")
            if show:
                print("  ", b[:n].decode("utf-8", "replace").replace("\n", " | "))
            return b
    except Exception as e:
        print(f"ERR {url[:160]} -> {e}")


h = get("https://elezionistorico.interno.gov.it/eligendo/opendata.php", show=False).decode("utf-8", "replace")
links = sorted(set(re.findall(r'(?:href|src|data-[a-z]+)="([^"]+)"', h)))
print([l for l in links if re.search(r"2022|camera|politic|zip|download|\.php", l, re.I)][:60])
i = h.find("2022"); print(h[i - 800:i + 1200] if i > 0 else "")
print("== Camera SPARQL semplice")
time.sleep(5)
get("https://dati.camera.it/sparql?" + urllib.parse.urlencode({"query": "SELECT * WHERE {?s ?p ?o} LIMIT 2", "format": "text/csv"}), n=600)
get("https://dati.camera.it/ocd-sparql-endpoint", n=300)
print("== Senato: classi")
get("https://dati.senato.it/sparql?" + urllib.parse.urlencode({"query": "PREFIX osr: <http://dati.senato.it/osr/> SELECT ?p (COUNT(*) AS ?n) WHERE { ?s a osr:Senatore; ?p ?o } GROUP BY ?p", "format": "text/csv"}), n=1500)
get("https://dati.senato.it/sparql?" + urllib.parse.urlencode({"query": "PREFIX osr: <http://dati.senato.it/osr/> SELECT ?p (COUNT(*) AS ?n) WHERE { ?s a osr:Adesione; ?p ?o } GROUP BY ?p", "format": "text/csv"}), n=1500)
