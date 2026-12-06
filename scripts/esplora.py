#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura): europee 2024 e Senato."""
import urllib.parse, urllib.request

UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
E = "https://elezionistorico.interno.gov.it/daithome/documenti/opendata/catalogoagid/"


def get(url, n=500, show=True):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=240) as r:
            b = r.read()
            print(f"OK {len(b)}B {url[:150]}")
            if show:
                print("  ", b[:n].decode("utf-8", "replace").replace("\n", " | "))
            return b
    except Exception as e:
        print(f"ERR {url[:150]} -> {e}")


for f in ["europee-2024-italia-livcomune.csv", "EUROPEE_2024_ITALIA_LivComune.csv"]:
    b = get(E + f, show=False)
    if b:
        t = b.decode("utf-8", "replace").splitlines()
        print("  righe", len(t)); print("  " + "\n  ".join(t[:3]))
S = "https://dati.senato.it/sparql?"
q = lambda x, n=2500: get(S + urllib.parse.urlencode({"query": "PREFIX osr: <http://dati.senato.it/osr/> " + x, "format": "text/csv"}), n=n)
q("SELECT ?o (COUNT(*) AS ?n) WHERE { ?s a osr:Senatore; osr:afferisce ?a. ?a osr:organo ?o. ?a osr:legislatura 19 } GROUP BY ?o ORDER BY DESC(?n) LIMIT 30")
q("SELECT ?p ?o WHERE { <http://dati.senato.it/gruppo/1> ?p ?o } LIMIT 20")
q("SELECT ?c (COUNT(*) AS ?n) WHERE { ?x a ?c } GROUP BY ?c ORDER BY DESC(?n) LIMIT 40")
