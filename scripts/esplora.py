#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura): elezioni e Parlamento."""
import io, re, urllib.parse, urllib.request, zipfile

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


print("== Eligendo / elezionistorico")
h = get("https://elezionistorico.interno.gov.it/eligendo/opendata.php", show=False)
if h:
    print(sorted(set(re.findall(r'href="([^"]+\.zip)"', h.decode("utf-8", "replace"))))[:80])
h = get("https://eligendo.interno.gov.it/opendata.php", show=False)
if h:
    print(sorted(set(re.findall(r'href="([^"]+\.zip)"', h.decode("utf-8", "replace"))))[:80])
print("== Camera SPARQL")
q = """SELECT ?gruppo (COUNT(DISTINCT ?d) AS ?n) WHERE {
 ?d a <http://dati.camera.it/ocd/deputato>; <http://dati.camera.it/ocd/rif_leg> <http://dati.camera.it/ocd/legislatura.rdf/repubblica_19>;
    <http://dati.camera.it/ocd/rif_mandatoCamera> ?m. FILTER NOT EXISTS {?m <http://dati.camera.it/ocd/endDate> ?e}
 ?d <http://dati.camera.it/ocd/aderisce> ?a. ?a <http://www.w3.org/2000/01/rdf-schema#label> ?gruppo. FILTER NOT EXISTS {?a <http://dati.camera.it/ocd/endDate> ?f}
} GROUP BY ?gruppo ORDER BY DESC(?n)"""
get("https://dati.camera.it/sparql?" + urllib.parse.urlencode({"query": q, "format": "text/csv"}), n=1500)
print("== Senato SPARQL")
q2 = """PREFIX osr: <http://dati.senato.it/osr/>
SELECT ?gruppo (COUNT(DISTINCT ?s) AS ?n) WHERE { ?s a osr:Senatore. ?s osr:mandato ?m. ?m osr:legislatura 19. FILTER NOT EXISTS {?m osr:fine ?f}
 ?ad osr:senatore ?s; osr:gruppo ?g; osr:legislatura 19. FILTER NOT EXISTS {?ad osr:fine ?x} ?g osr:denominazione ?dn. ?dn osr:titolo ?gruppo. FILTER NOT EXISTS {?dn osr:fine ?y}
} GROUP BY ?gruppo ORDER BY DESC(?n)"""
get("https://dati.senato.it/sparql?" + urllib.parse.urlencode({"query": q2, "format": "text/csv"}), n=1500)
