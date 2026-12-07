#!/usr/bin/env python3
"""Scuole per comune (Ministero dell'Istruzione e del Merito, open data, IODL 2.0) -> site/data/scuole.csv

- Sedi scolastiche statali e paritarie dell'anno scolastico più recente, per grado (anagrafe scuole).
- Alunni e classi (statali e paritarie) e alunni con cittadinanza non italiana (statali), ultimo anno disponibile.
Le scuole sono legate al comune con il codice catastale, convertito in codice ISTAT con l'Elenco dei comuni.
Colonne: c, sc (sedi), inf, pri, s1, s2, alu (alunni primaria e secondarie), apc (alunni per classe), stra (% stranieri)
"""
import csv, io, json, re, sys, unicodedata, urllib.request
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
M = "https://dati.istruzione.it/opendata/opendata/catalogo/elements1/"
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
ELENCO = "https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.csv"


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
        return r.read()


def ultimo(area, ds, prefisso, n=1):
    h = get(M + f"leaf/?area={area}&datasetId={ds}").decode("utf-8", "replace")
    fs = sorted(set(re.findall(prefisso + r"\d{14}\.csv", h)))
    if not fs:
        sys.exit(f"nessun file per {ds}")
    return fs[-n:]


def leggi(f):
    return list(csv.DictReader(io.StringIO(get(M + f).decode("utf-8", "replace"))))


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s.split("/")[0])


def grado(t):
    t = t.upper()
    if "INFANZIA" in t: return "inf"
    if "PRIMARIA" in t: return "pri"
    if "PRIMO GRADO" in t: return "s1"
    if re.search(r"LICEO|TECNIC|IST TEC|IST PROF|PROFESSION|ARTE|SECONDO GRADO|MAGISTRAL|ISTITUTO SUPERIORE|II GRADO", t): return "s2"
    return None


def main():
    an_s = ultimo("Scuole", "DS0400SCUANAGRAFESTAT", "SCUANAGRAFESTAT", 3)
    an_p = ultimo("Scuole", "DS0410SCUANAGRAFEPAR", "SCUANAGRAFEPAR", 3)
    anno = an_s[-1][15:21]
    print("anagrafe", an_s, an_p)
    # Belfiore -> ISTAT
    rows = list(csv.reader(io.StringIO(get(ELENCO).decode("latin-1")), delimiter=";"))
    h = [x.replace("\n", " ") for x in rows[0]]
    ic = next(i for i, x in enumerate(h) if x.startswith("Codice Comune formato alfanumerico"))
    ib = next(i for i, x in enumerate(h) if x.startswith("Codice Catastale"))
    idn = next(i for i, x in enumerate(h) if x.startswith("Denominazione in italiano"))
    bel = {r[ib]: (r[ic], r[idn], r[0].zfill(2)) for r in rows[1:] if len(r) > ib}
    topo = json.loads((OUT / "italia.topo.json").read_text())
    gp = {g["properties"]["c"]: g["properties"] for g in topo["objects"]["comuni"]["geometries"]}
    byname = defaultdict(list)
    for c, p in gp.items():
        byname[(p["rc"], norm(p["n"]))].append(c)

    def istat(b):
        if b not in bel:
            return None
        c, nome, rc = bel[b]
        if c in gp:
            return c
        cs = byname.get((str(int(rc) // 10).zfill(2) if len(rc) == 3 else rc, norm(nome)), [])
        return cs[0] if len(cs) == 1 else None

    scuola2com, tipi = {}, defaultdict(int)
    S = defaultdict(lambda: defaultdict(int))
    for files, stat in ((an_s, True), (an_p, False)):
        for i, f in enumerate(files):
            ultimo_anno = i == len(files) - 1
            for r in leggi(f):
                c = istat(r["CODICECOMUNESCUOLA"])
                if not c:
                    continue
                scuola2com.setdefault(r["CODICESCUOLA"], c)
                if not ultimo_anno or (stat and r.get("SEDESCOLASTICA", "SI") != "SI"):
                    continue
                g = grado(r["DESCRIZIONETIPOLOGIAGRADOISTRUZIONESCUOLA"])
                tipi[(r["DESCRIZIONETIPOLOGIAGRADOISTRUZIONESCUOLA"], g)] += 1
                if g:
                    S[c][g] += 1; S[c]["sc"] += 1
    print("tipologie:", sorted(tipi.items(), key=lambda x: -x[1])[:40])
    print("scuole con comune:", len(scuola2com))
    fa = ultimo("Studenti", "DS0030ALUCORSOINDCLASTA", "ALUCORSOINDCLASTA") + ultimo("Studenti", "DS0040ALUCORSOINDCLAPAR", "ALUCORSOINDCLAPAR")
    anno_alu = fa[0][17:23]
    persi = 0
    for f in fa:
        for r in leggi(f):
            c = scuola2com.get(r["CODICESCUOLA"])
            if not c:
                persi += 1; continue
            S[c]["alu"] += int(r["ALUNNIMASCHI"] or 0) + int(r["ALUNNIFEMMINE"] or 0)
            S[c]["cl"] += int(r["CLASSI"] or 0)
    for r in leggi(ultimo("Studenti", "DS0050ALUITASTRACITSTA", "ALUITASTRACITSTA")[0]):
        c = scuola2com.get(r["CODICESCUOLA"])
        if c:
            S[c]["ct"] += int(r["ALUNNI"] or 0); S[c]["cs"] += int(r["ALUNNICITTADINANZANONITALIANA"] or 0)
    print("righe studenti senza comune:", persi, "comuni con scuole:", len(S))
    out = []
    for c in sorted(gp):
        s = S.get(c, {})
        out.append([c, s.get("sc", 0), s.get("inf", 0), s.get("pri", 0), s.get("s1", 0), s.get("s2", 0), s.get("alu", 0),
                    f"{s['alu'] / s['cl']:.1f}" if s.get("cl") else "", f"{s['cs'] / s['ct'] * 100:.1f}" if s.get("ct") else ""])
    senza_pri = sum(1 for o in out if o[3] == 0)
    print("comuni senza primaria:", senza_pri, "senza scuole:", sum(1 for o in out if o[1] == 0))
    if sum(o[1] for o in out) < 40000:
        sys.exit("troppe poche scuole, non salvo")
    with open(OUT / "scuole.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["c", "sc", "inf", "pri", "s1", "s2", "alu", "apc", "stra"])
        w.writerows(out)
    T = lambda k: sum(s.get(k, 0) for s in S.values())
    mp = OUT / "meta.json"
    meta = json.loads(mp.read_text())
    meta["scuole"] = {"anno": f"{anno[:4]}/{anno[4:]}", "anno_alunni": f"{anno_alu[:4]}/{anno_alu[4:]}", "sedi": T("sc"),
                      "alunni": T("alu"), "apc": round(T("alu") / T("cl"), 1), "stra": round(T("cs") / T("ct") * 100, 1),
                      "senza_primaria": senza_pri}
    mp.write_text(json.dumps(meta, ensure_ascii=False))
    print(meta["scuole"])


if __name__ == "__main__":
    main()
