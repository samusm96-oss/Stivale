#!/usr/bin/env python3
"""Camera oggi: deputati in carica, gruppo attuale e luogo di elezione (dati.camera.it, dump RDF della XIX legislatura,
CC BY-SA 4.0) -> site/data/camera.json

I dump (deputato-19, mandatoCamera-19, elezione-19, gruppoParlamentare-19) sono file di triple N-Triples zippati.
Deputato in carica = mandato senza data di fine; gruppo attuale = adesione senza data di fine.
"""
import io, json, re, sys, time, urllib.request, zipfile
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
O = "http://dati.camera.it/ocd/"
REGIONI = ["Piemonte", "Valle d'Aosta", "Lombardia", "Trentino-Alto Adige", "Veneto", "Friuli-Venezia Giulia", "Liguria",
           "Emilia-Romagna", "Toscana", "Umbria", "Marche", "Lazio", "Abruzzo", "Molise", "Campania", "Puglia", "Basilicata",
           "Calabria", "Sicilia", "Sardegna"]
TRIPLA = re.compile(r'^(\S+)\s+<([^>]+)>\s+(.+?)\s*\.\s*$')


def triple(nome):
    with urllib.request.urlopen(urllib.request.Request(f"{O}dump/{nome}-19.rdf.zip", headers=UA), timeout=300) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    G = defaultdict(lambda: defaultdict(list))
    for line in z.read(z.namelist()[0]).decode("utf-8", "replace").splitlines():
        m = TRIPLA.match(line)
        if not m:
            continue
        s, p, o = m.groups()
        s = s.strip("<>")
        if o.startswith("<"):
            o = o[1:-1]
        else:
            o = re.sub(r'^"(.*)"(\^\^<[^>]+>|@\w+)?$', r"\1", o).replace('\\"', '"')
        G[s][p].append(o)
    return G


def uno(G, s, *ps):
    for p in ps:
        v = G[s].get(p)
        if v:
            return v[0]
    return ""


def main():
    dep, man, ele, grp = triple("deputato"), triple("mandatoCamera"), triple("elezione"), triple("gruppoParlamentare")
    gruppi = {g: (uno(grp, g, "http://purl.org/dc/elements/1.1/title", "http://www.w3.org/2000/01/rdf-schema#label").split(" (")[0].title().replace("D'Italia", "d'Italia"),
                  uno(grp, g, "http://purl.org/dc/terms/alternative")) for g in grp if uno(grp, g, "http://www.w3.org/1999/02/22-rdf-syntax-ns#type").endswith("gruppoParlamentare")}
    print("gruppi:", list(gruppi.values()))
    # composizione: gruppo -siComponeDi-> nodo con il deputato e le date; adesione attuale = senza data di fine
    membri, pred_adesione = {}, set()
    for g in gruppi:
        for b in grp[g].get(O + "siComponeDi", []):
            B = grp.get(b, {})
            pred_adesione |= set(B.keys())
            if B.get(O + "endDate"):
                continue
            for vs in B.values():
                for v in vs:
                    if "deputato.rdf" in v:
                        membri[re.sub(r"_\d+$", "", v) + "_19" if not v.endswith("_19") else v] = g
    out, senza = [], 0
    for d, P in list(dep.items()):
        if not uno(dep, d, "http://www.w3.org/1999/02/22-rdf-syntax-ns#type").endswith("/deputato"):
            continue
        mandati = P.get(O + "rif_mandatoCamera", [])
        attivo = [m for m in mandati if m in man and not man[m].get(O + "endDate")]
        if not attivo:
            continue
        m = attivo[0]
        e = uno(man, m, O + "rif_elezione")
        g_att = membri.get(d, "")
        if not g_att:
            senza += 1
        cov = uno(ele, e, "http://purl.org/dc/elements/1.1/coverage")
        reg = next((r for r in REGIONI if cov.upper().replace("-", " ").startswith(r.upper().replace("-", " ").split("/")[0][:8])), "")
        out.append({"n": f"{uno(dep, d, 'http://xmlns.com/foaf/0.1/firstName').title()} {uno(dep, d, 'http://xmlns.com/foaf/0.1/surname').title()}",
                    "g": gruppi.get(g_att, ("n.d.", ""))[0], "gs": gruppi.get(g_att, ("", ""))[1], "c": cov.title(), "r": reg,
                    "t": uno(ele, e, O + "tipoElezione"), "l": uno(ele, e, O + "lista").title(),
                    "id": re.sub(r".*/d(\d+)_19$", r"\1", d)})
    print("predicati adesione:", pred_adesione)
    conta = defaultdict(int)
    for x in out:
        conta[x["g"]] += 1
    if senza > 20:
        sys.exit(f"{senza} deputati senza gruppo attuale: struttura cambiata, non salvo")
    print("deputati in carica:", len(out), "senza gruppo:", senza, sorted(conta.items(), key=lambda x: -x[1]))
    print("esempio:", out[:2], "senza regione:", sum(1 for x in out if not x["r"]))
    if not 380 <= len(out) <= 400:
        sys.exit("numero di deputati anomalo, non salvo")
    (OUT / "camera.json").write_text(json.dumps(sorted(out, key=lambda x: (x["r"], x["n"])), ensure_ascii=False, separators=(",", ":")))
    mp = OUT / "meta.json"
    meta = json.loads(mp.read_text())
    meta["camera"] = {"letto": time.strftime("%Y-%m-%d"), "deputati": len(out), "gruppi": dict(conta)}
    mp.write_text(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
