#!/usr/bin/env python3
"""Senato oggi: senatori in carica e gruppo parlamentare attuale (dati.senato.it, SPARQL, CC BY 3.0) -> site/data/senato.json

Per ogni senatore in carica nella XIX legislatura: nome, gruppo attuale, regione di elezione (vuota per i senatori a vita
e di diritto). Si riscarica a ogni giro dei dati periodici.
"""
import csv, io, json, sys, time, urllib.parse, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
PRE = "PREFIX osr: <http://dati.senato.it/osr/> PREFIX ocd: <http://dati.camera.it/ocd/> PREFIX foaf: <http://xmlns.com/foaf/0.1/> "


def sparql(q):
    url = "https://dati.senato.it/sparql?" + urllib.parse.urlencode({"query": PRE + q, "format": "text/csv"})
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return list(csv.DictReader(io.StringIO(r.read().decode("utf-8"))))
        except Exception as e:
            print("  tentativo", i + 1, e); time.sleep(5 * (i + 1))
    sys.exit("SPARQL Senato non raggiungibile")


def main():
    sen = sparql("""SELECT DISTINCT ?s ?nome ?cognome ?tipo ?reg WHERE {
      ?s a osr:Senatore; foaf:firstName ?nome; foaf:lastName ?cognome; osr:mandato ?m.
      ?m osr:legislatura 19. FILTER NOT EXISTS {?m osr:fine ?f}
      OPTIONAL {?m osr:tipoMandato ?tipo} OPTIONAL {?m osr:regioneElezione ?reg} }""")
    ade = sparql("""SELECT ?s ?g ?inizio WHERE { ?s a osr:Senatore; ocd:aderisce ?a. ?a osr:legislatura 19; osr:gruppo ?g; osr:inizio ?inizio.
      FILTER NOT EXISTS {?a osr:fine ?f} }""")
    den = sparql("""SELECT ?g ?titolo ?sigla WHERE { ?g a ocd:gruppoParlamentare; osr:denominazione ?d. ?d osr:titolo ?titolo.
      OPTIONAL {?d osr:titoloBreve ?sigla} FILTER NOT EXISTS {?d osr:fine ?f} }""")
    print("senatori", len(sen), "adesioni", len(ade), "denominazioni", len(den))
    nomi = {}
    for d in den:
        nomi[d["g"]] = (d["titolo"], d.get("sigla") or "")
    grp = {}
    for a in ade:
        if a["s"] not in grp or a["inizio"] > grp[a["s"]][1]:
            grp[a["s"]] = (a["g"], a["inizio"])
    out = {}
    for s in sen:
        if s["s"] not in grp:  # mandato senza data di fine ma nessun gruppo attuale: non più in carica
            continue
        g = grp[s["s"]][0]
        out[s["s"]] = {"n": f"{s['nome'].strip().title()} {s['cognome'].strip().title()}", "g": nomi.get(g, ("", ""))[0] or "n.d.",
                       "r": (s.get("reg") or "").strip().title(), "t": (s.get("tipo") or "").strip()}
    gruppi = {}
    for v in out.values():
        gruppi[v["g"]] = gruppi.get(v["g"], 0) + 1
    print("in carica:", len(out), sorted(gruppi.items(), key=lambda x: -x[1]))
    print("regioni:", sorted({v["r"] for v in out.values()}))
    if not 190 <= len(out) <= 215:
        sys.exit("numero di senatori anomalo, non salvo")
    (OUT / "senato.json").write_text(json.dumps(sorted(out.values(), key=lambda v: (v["r"], v["n"])), ensure_ascii=False, separators=(",", ":")))
    mp = OUT / "meta.json"
    meta = json.loads(mp.read_text())
    meta["senato"] = {"letto": time.strftime("%Y-%m-%d"), "senatori": len(out), "gruppi": gruppi}
    mp.write_text(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
