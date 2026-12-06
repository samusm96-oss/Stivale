#!/usr/bin/env python3
"""Prova a secco di elezioni.europee() e sonda della composizione del Senato."""
import sys, urllib.parse, urllib.request
sys.path.insert(0, "scripts")
import elezioni
sys.argv.append("--forza")
elezioni.europee()
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
q = "PREFIX osr: <http://dati.senato.it/osr/> PREFIX ocd: <http://dati.camera.it/ocd/> " + """
SELECT ?ad ?p ?o WHERE { ?s a osr:Senatore; osr:mandato ?m. ?m osr:legislatura 19. FILTER NOT EXISTS {?m osr:fine ?f}
 ?s ocd:aderisce ?ad. ?ad ?p ?o } LIMIT 30"""
with urllib.request.urlopen(urllib.request.Request("https://dati.senato.it/sparql?" + urllib.parse.urlencode({"query": q, "format": "text/csv"}), headers=UA), timeout=120) as r:
    print(r.read().decode()[:3000])
