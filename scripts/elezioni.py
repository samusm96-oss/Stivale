#!/usr/bin/env python3
"""Elezioni politiche 25 settembre 2022, Camera dei deputati, per comune -> site/data/elezioni.csv, collegi.json

Fonte: Ministero dell'Interno, Eligendo / Archivio storico delle elezioni, open data (IODL 2.0 / CC BY):
scrutini a livello di comune per il territorio nazionale e per la Valle d'Aosta, elenco collegi-comuni.
Per ogni comune: affluenza, voti di lista (percentuali sui voti validi alle liste), primo partito, collegio
uninominale. Per ogni collegio uninominale: candidato con più voti (eletto il 25/9/2022), sostegno, distacco.
I dati non cambiano: lo script gira solo se manca il file o con --forza.
"""
import csv, io, json, re, sys, unicodedata, urllib.request
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
E = "https://elezionistorico.interno.gov.it/daithome/documenti/opendata/catalogoagid/"
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
LISTE = [("FDI", r"FRATELLI D'ITALIA"), ("PD", r"PARTITO DEMOCRATICO"), ("M5S", r"MOVIMENTO 5 STELLE"),
         ("LEGA", r"^LEGA"), ("FI", r"FORZA ITALIA"), ("AZIV", r"AZIONE"), ("AVS", r"ALLEANZA VERDI"),
         ("PE", r"\+EUROPA|PIU' EUROPA"), ("NM", r"NOI MODERATI"), ("SVP", r"SVP|SÜDTIROLER|SUDTIROLER"),
         ("IC", r"IMPEGNO CIVICO"), ("IX", r"ITALEXIT"), ("UP", r"UNIONE POPOLARE"), ("ISP", r"ITALIA SOVRANA")]
REG = {"PIEMONTE": "01", "VALLE D'AOSTA": "02", "VALLE D`AOSTA": "02", "VALLE DAOSTA": "02", "LOMBARDIA": "03", "TRENTINO": "04", "VENETO": "05", "FRIULI": "06",
       "LIGURIA": "07", "EMILIA": "08", "TOSCANA": "09", "UMBRIA": "10", "MARCHE": "11", "LAZIO": "12", "ABRUZZO": "13",
       "MOLISE": "14", "CAMPANIA": "15", "PUGLIA": "16", "BASILICATA": "17", "CALABRIA": "18", "SICILIA": "19", "SARDEGNA": "20"}


def get(f):
    with urllib.request.urlopen(urllib.request.Request(E + f, headers=UA), timeout=300) as r:
        b = r.read()
    for enc in ("utf-8", "latin-1"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            pass


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s.split("/")[0])


def lista(d):
    d = d.upper()
    for k, rx in LISTE:
        if re.search(rx, d):
            return k
    return "ALTRI"


def n(v):
    try:
        return int(str(v).replace(".", "").strip() or 0)
    except ValueError:
        return 0


def reg_of(circ):
    c = circ.upper().replace("TRENTINO-ALTO ADIGE", "TRENTINO").replace("FRIULI-VENEZIA GIULIA", "FRIULI")
    return next((v for k, v in REG.items() if c.startswith(k)), None)


def main():
    if (OUT / "elezioni.csv").exists() and "--forza" not in sys.argv:
        print("elezioni 2022 già presenti"); return
    righe = []
    for f in ("Camera_Italia_LivComune.csv", "Camera_VAosta_LivComune.csv"):
        t = get(f)
        rd = list(csv.DictReader(io.StringIO(t), delimiter=";"))
        print(f, len(rd), "righe", list(rd[0].keys())[:20] if rd else "")
        righe += [(f, r) for r in rd]
    # comune+collegio: elettori/votanti e voti di lista e candidato
    C = {}
    cand = defaultdict(lambda: defaultdict(int))
    sostegno = defaultdict(set)
    for f, r in righe:
        g = lambda *k: next((r[x] for x in k if x in r and r[x] not in (None, "")), "")
        circ, coll, com = g("CIRC-REG", "CIRCOSCRIZIONE", "REGIONE"), g("COLLUNINOM", "COLLEGIO UNINOMINALE", "COLLEGIO"), g("COMUNE")
        if not com:
            continue
        k = (circ, coll, com)
        c = C.setdefault(k, {"el": n(g("ELETTORITOT")), "vo": n(g("VOTANTITOT")), "liste": defaultdict(int), "cand": {}})
        ds = g("DESCRLISTA")
        if ds:
            c["liste"][lista(ds)] += n(g("VOTILISTA"))
        nome = (g("NOME") + " " + g("COGNOME")).strip().title()
        if nome:
            c["cand"][nome] = n(g("VOTICANDIDATO", "TOTVOTI"))
            if ds:
                sostegno[(coll or circ, nome)].add(lista(ds))
    for (circ, coll, com), c in C.items():
        for nome, v in c["cand"].items():
            cand[coll or circ][nome] += v
    # collegi: eletto = più voti
    def schieramento(s):
        if s & {"FDI", "LEGA", "FI", "NM"}: return "cdx"
        if s & {"PD", "AVS", "PE", "IC"}: return "csx"
        if "M5S" in s: return "m5s"
        if "AZIV" in s: return "aziv"
        if "SVP" in s: return "svp"
        return "altri"
    COLL = {}
    for coll, cs in cand.items():
        tot = sum(cs.values()) or 1
        o = sorted(cs.items(), key=lambda x: -x[1])
        w, s2 = o[0], o[1] if len(o) > 1 else (None, 0)
        COLL[coll] = {"e": w[0], "s": schieramento(sostegno[(coll, w[0])]), "p": round(w[1] / tot * 100, 1),
                      "sec": s2[0], "ss": schieramento(sostegno[(coll, s2[0])]) if s2[0] else "", "sp": round(s2[1] / tot * 100, 1)}
    print("collegi uninominali:", len(COLL), "per schieramento:", {k: sum(1 for v in COLL.values() if v["s"] == k) for k in set(v["s"] for v in COLL.values())})

    topo = json.loads((OUT / "italia.topo.json").read_text())
    gp = {g["properties"]["c"]: g["properties"] for g in topo["objects"]["comuni"]["geometries"]}
    byreg, bynat = defaultdict(list), defaultdict(list)
    for c, p in gp.items():
        byreg[(p["rc"], norm(p["n"]))].append(c); bynat[norm(p["n"])].append(c)
    agg, persi = {}, []
    for (circ, coll, com), c in C.items():
        rc = reg_of(circ)
        cands = byreg.get((rc, norm(com))) or (bynat.get(norm(com)) if len(bynat.get(norm(com), [])) == 1 else None)
        if not cands:  # nomi bilingui o abbreviati: prefisso unico nella regione
            pre = [c2 for (r2, nm), cs in byreg.items() if r2 == rc and (nm.startswith(norm(com)) or norm(com).startswith(nm)) for c2 in cs]
            cands = pre if len(pre) == 1 else None
        if not cands or len(cands) != 1:
            persi.append(com); continue
        code = cands[0]
        a = agg.setdefault(code, {"el": 0, "vo": 0, "liste": defaultdict(int), "coll": defaultdict(int)})
        a["el"] += c["el"]; a["vo"] += c["vo"]; a["coll"][coll or circ] += c["el"]
        for l, v in c["liste"].items():
            a["liste"][l] += v
    print("comuni abbinati:", len(agg), "non abbinati:", len(set(persi)), sorted(set(persi))[:20], "senza dato in mappa:", len(set(gp) - set(agg)))
    if len(agg) < 7500:
        sys.exit("troppi pochi comuni, non salvo")
    keys = [k for k, _ in LISTE] + ["ALTRI"]
    tot_it = defaultdict(int); el_it = vo_it = 0
    with open(OUT / "elezioni.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["c", "aff", "p1", "coll", "ncoll"] + keys)
        for code in sorted(agg):
            a = agg[code]; tv = sum(a["liste"].values()) or 1
            el_it += a["el"]; vo_it += a["vo"]
            for l, v in a["liste"].items():
                tot_it[l] += v
            p1 = max(a["liste"].items(), key=lambda x: x[1])[0] if a["liste"] else ""
            coll = max(a["coll"].items(), key=lambda x: x[1])[0]
            w.writerow([code, f"{a['vo'] / a['el'] * 100:.1f}" if a["el"] else "", p1, coll, len(a["coll"])] +
                       [f"{a['liste'].get(k, 0) / tv * 100:.1f}" for k in keys])
    (OUT / "collegi.json").write_text(json.dumps(COLL, ensure_ascii=False, separators=(",", ":")))
    tv = sum(tot_it.values())
    mp = OUT / "meta.json"
    meta = json.loads(mp.read_text())
    meta["elezioni"] = {"data": "2022-09-25", "aff": round(vo_it / el_it * 100, 2), "liste": {k: round(tot_it.get(k, 0) / tv * 100, 2) for k in keys},
                        "collegi": {k: sum(1 for v in COLL.values() if v["s"] == k) for k in set(v["s"] for v in COLL.values())}, "comuni": len(agg)}
    mp.write_text(json.dumps(meta, ensure_ascii=False))
    print(meta["elezioni"])


LISTE_EU = [("FDI", r"FRATELLI D'ITALIA"), ("PD", r"PARTITO DEMOCRATICO"), ("M5S", r"MOVIMENTO 5 STELLE"),
            ("FI", r"FORZA ITALIA"), ("LEGA", r"^LEGA"), ("AVS", r"ALLEANZA VERDI"), ("SUE", r"STATI UNITI D'EUROPA"),
            ("AZ", r"AZIONE"), ("PTD", r"PACE TERRA DIGNIT"), ("LIB", r"^LIBERTA"), ("SVP", r"SVP|SUDTIROLER")]


def europee():
    """Europee 9 giugno 2024 per comune -> site/data/europee.csv"""
    if (OUT / "europee.csv").exists() and "--forza" not in sys.argv:
        print("europee 2024 già presenti"); return
    rd = list(csv.DictReader(io.StringIO(get("europee-2024-italia-livcomune.csv")), delimiter=";"))
    print("europee righe", len(rd))
    lk = lambda d: next((k for k, rx in LISTE_EU if re.search(rx, d.upper())), "ALTRI")
    C = {}
    for r in rd:
        k = (r["DESCREGIONE"], r["DESCPROVINCIA"], r["DESCCOMUNE"])
        c = C.setdefault(k, {"el": n(r["ELETTORI"]), "vo": n(r["VOTANTI"]), "l": defaultdict(int)})
        c["l"][lk(r["DESCLISTA"])] += n(r["NUMVOTI"])
    topo = json.loads((OUT / "italia.topo.json").read_text())
    gp = {g["properties"]["c"]: g["properties"] for g in topo["objects"]["comuni"]["geometries"]}
    byreg = defaultdict(list)
    for c, p in gp.items():
        byreg[(p["rc"], norm(p["n"]))].append(c)
    keys = [k for k, _ in LISTE_EU] + ["ALTRI"]
    out, persi, tot, el_it, vo_it = {}, [], defaultdict(int), 0, 0
    for (reg, prov, com), c in C.items():
        rc = reg_of(reg)
        cs = byreg.get((rc, norm(com)))
        if not cs:
            pre = [c2 for (r2, nm), x in byreg.items() if r2 == rc and (nm.startswith(norm(com)) or norm(com).startswith(nm)) for c2 in x]
            cs = pre if len(pre) == 1 else None
        if not cs or len(cs) != 1:
            persi.append(com); continue
        tv = sum(c["l"].values()) or 1
        el_it += c["el"]; vo_it += c["vo"]
        for l, v in c["l"].items():
            tot[l] += v
        out[cs[0]] = [cs[0], f"{c['vo'] / c['el'] * 100:.1f}" if c["el"] else "", max(c["l"].items(), key=lambda x: x[1])[0]] + \
                     [f"{c['l'].get(k, 0) / tv * 100:.1f}" for k in keys]
    print("europee: comuni", len(out), "non abbinati", len(persi), persi[:15])
    if len(out) < 7500:
        sys.exit("europee: troppi pochi comuni")
    with open(OUT / "europee.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["c", "aff", "p1"] + keys); w.writerows(sorted(out.values()))
    tv = sum(tot.values())
    mp = OUT / "meta.json"
    meta = json.loads(mp.read_text())
    meta["europee"] = {"data": "2024-06-09", "aff": round(vo_it / el_it * 100, 2), "liste": {k: round(tot.get(k, 0) / tv * 100, 2) for k in keys}, "comuni": len(out)}
    mp.write_text(json.dumps(meta, ensure_ascii=False))
    print(meta["europee"])


if __name__ == "__main__":
    main()
    europee()
