#!/usr/bin/env python3
"""Sonde: dump RDF della Camera (XIX legislatura)."""
import io, urllib.request, zipfile
from collections import Counter
import rdflib
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
for n in ["deputato-19", "gruppoParlamentare-19", "adesioneGruppo-19", "mandatoCamera-19", "elezione-19"]:
    u = f"https://dati.camera.it/ocd/dump/{n}.rdf.zip"
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300) as r:
            b = r.read()
    except Exception as e:
        print("ERR", n, e); continue
    z = zipfile.ZipFile(io.BytesIO(b)); names = z.namelist()
    print("OK", n, len(b), names[:3])
    raw = z.read(names[0]); print("  inizio:", raw[:400])
    g = rdflib.Graph()
    for fmt in ("xml", "turtle", "nt", "json-ld"):
        try:
            g.parse(data=raw, format=fmt); print("  formato", fmt); break
        except Exception as e:
            print("  non", fmt, str(e)[:80])
    print("  triple", len(g))
    print("  tipi", Counter(str(o) for o in g.objects(None, rdflib.RDF.type)).most_common(8))
    print("  predicati", Counter(str(p) for p in g.predicates()).most_common(40))
    s = next(iter(g.subjects(rdflib.RDF.type, None)))
    for p, o in list(g.predicate_objects(s))[:25]:
        print("   ", p, "=>", str(o)[:120])
