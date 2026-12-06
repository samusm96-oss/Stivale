#!/usr/bin/env python3
"""Lavoro per provincia (ISTAT, Rilevazione sulle forze di lavoro, dati annuali) -> site/data/lavoro.csv

Fonte: esploradati.istat.it SDMX (CC BY 4.0). Le stime provinciali usano le province "storiche"
(codici NUTS 2006 + IT108-IT111): ogni comune riceve il valore della provincia storica a cui
appartiene secondo l'Elenco dei comuni ISTAT, così anche le nuove province sarde del 2026 sono coperte.
Colonne: c, area (codice ISTAT), dis (disoccupazione 15-74 %), dis0 (stesso dato anno base),
occ (occupazione 15-64 %), giov (disoccupazione 15-24 %).
"""
import csv, io, json, re, sys, unicodedata, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
WS = "https://esploradati.istat.it/SDMXWS/rest"
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
CSVH = {"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}
ELENCO = "https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.csv"


def get(url, headers=None, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=dict(UA, **(headers or {})))
            with urllib.request.urlopen(req, timeout=240) as r:
                return r.read()
        except Exception as e:
            print("  tentativo", i + 1, url[:120], e)
            if i == tries - 1:
                raise


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = s.split("/")[0].replace("provincia di ", "").replace("citta metropolitana di ", "")
    return re.sub(r"[^a-z]", "", s)


def dims(flow):
    x = get(f"{WS}/dataflow/IT1/{flow}/1.0?references=datastructure").decode()
    return re.findall(r'<structure:Dimension id="([^"]+)"', x)


def serie(flow, tipo, eta, da):
    """Restituisce {area: {anno: valore}} per sesso totale, tutti i titoli, tutte le cittadinanze."""
    ds = dims(flow)
    want = {"FREQ": "A", "DATA_TYPE": tipo, "SEX": "9", "AGE": eta}
    key = ".".join(want.get(d, "") for d in ds)
    t = get(f"{WS}/data/IT1,{flow},1.0/{key}?startPeriod={da}", CSVH).decode("utf-8")
    out = {}
    for r in csv.DictReader(io.StringIO(t)):
        if any(r.get(d) not in (None, "", "TOTAL", "99", "9", "ALL") for d in ds if d not in want and d != "REF_AREA"):
            continue
        if r["OBS_VALUE"]:
            out.setdefault(r["REF_AREA"], {})[int(r["TIME_PERIOD"])] = float(r["OBS_VALUE"])
    print(f"{flow} {tipo} {eta}: {len(out)} aree")
    return out


def nomi_aree():
    """Nomi dei territori dal codelist collegato al dataflow (struttura SDMX completa)."""
    x = get(f"{WS}/dataflow/IT1/151_914/1.0?references=all").decode("utf-8")
    out = {}
    for blk in re.findall(r"<structure:Codelist\b.*?</structure:Codelist>", x, re.S):
        if "ITTER" not in blk[:300]:
            continue
        for m in re.finditer(r'<structure:Code\b[^>]*\bid="([^"]+)"[^>]*>(.*?)</structure:Code>', blk, re.S):
            n = re.search(r'<common:Name xml:lang="it">([^<]+)</common:Name>', m.group(2))
            if n:
                out[m.group(1)] = n.group(1)
    print("nomi territori:", len(out), list(out.items())[:3])
    return out


def main():
    da = 2018
    dis = serie("151_914", "UNEM_R", "Y15-74", da)
    giov = serie("151_914", "UNEM_R", "Y15-24", da)
    occ = serie("150_915", "EMP_R", "Y15-64", da)
    anno = max(max(v) for k, v in dis.items() if k == "IT")
    base = 2019
    nomi = nomi_aree()
    # province: NUTS3 (5 caratteri) e nuove province ISTAT (IT1xx); Bolzano e Trento sono NUTS2 (ITD1, ITD2)
    prov = {a for a in dis if re.fullmatch(r"IT[C-G]\w\w|IT1\d\d", a)} | ({"ITD1", "ITD2"} & set(dis))
    pern = {}
    for a in prov:
        if a in nomi:
            pern[norm(nomi[a])] = a
    for alias, a in {"bolzano": "ITD1", "trento": "ITD2"}.items():
        pern.setdefault(alias, a)
    for k in list(pern):
        pern.setdefault(k.replace("di", "", 1) if k.startswith("reggiodi") else k, pern[k])  # Reggio di Calabria
    print("province con dato:", len(prov), "con nome:", len(pern))

    rows = list(csv.reader(io.StringIO(get(ELENCO).decode("latin-1")), delimiter=";"))
    h = [x.replace("\n", " ") for x in rows[0]]
    ic = next(i for i, x in enumerate(h) if x.startswith("Codice Comune formato alfanumerico"))
    ip = next(i for i, x in enumerate(h) if x.startswith("Denominazione dell'Unit"))
    ist = next(i for i, x in enumerate(h) if x.startswith("Codice Provincia (Storico)"))
    topo = json.loads((OUT / "italia.topo.json").read_text())
    gp = {g["properties"]["c"]: g["properties"] for g in topo["objects"]["comuni"]["geometries"]}
    geo = set(gp)
    byname = {}
    for c, g in gp.items():
        byname.setdefault((g["rc"], norm(g["n"])), []).append(c)
    idn = next(i for i, x in enumerate(h) if x.startswith("Denominazione in italiano"))

    # provincia storica -> area ISTAT: per nome; i codici storici delle province sarde/nuove si risolvono col nome
    storico = {}
    for r in rows[1:]:
        if len(r) > ip:
            storico.setdefault(r[ist], set()).add(norm(r[ip]))
    out, persi, senza = [], 0, set()
    for r in rows[1:]:
        if len(r) <= ip:
            continue
        c = r[ic]
        a = pern.get(norm(r[ip]))
        if a is None:
            for n in storico.get(r[ist], ()):
                a = a or pern.get(n)
        if a is None:
            senza.add(r[ip]); continue
        if c not in geo:  # comuni ricodificati (es. Sardegna 2026): stesso nome nella stessa regione
            cand = byname.get((r[0].zfill(2), norm(r[idn])), [])
            if len(cand) != 1:
                persi += 1; continue
            c = cand[0]
        f = lambda s, y: (f"{s[a][y]:.1f}" if a in s and y in s[a] else "")
        out.append([c, a, f(dis, anno), f(dis, base), f(occ, anno), f(giov, anno)])
    print("comuni:", len(out), "fuori mappa:", persi, "province senza dato:", sorted(senza))
    print("comuni in mappa senza dato:", len(geo - {o[0] for o in out}))
    if len(out) < 7000:
        sys.exit("troppi pochi comuni, non salvo")
    with open(OUT / "lavoro.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["c", "area", "dis", "dis0", "occ", "giov"])
        w.writerows(sorted(out))
    aree = {a: {"n": nomi.get(a, a), "dis": dis.get(a, {}).get(anno), "occ": occ.get(a, {}).get(anno)} for a in sorted(prov)}
    it = lambda s, y=anno: s.get("IT", {}).get(y)
    (OUT / "lavoro_aree.json").write_text(json.dumps(aree, ensure_ascii=False, separators=(",", ":")))
    mp = OUT / "meta.json"
    meta = json.loads(mp.read_text())
    meta["lavoro"] = {"anno": anno, "base": base, "dis_it": it(dis), "dis_it0": it(dis, base), "occ_it": it(occ),
                      "giov_it": it(giov), "province": len(prov), "comuni": len(out)}
    mp.write_text(json.dumps(meta, ensure_ascii=False))
    print(meta["lavoro"])


if __name__ == "__main__":
    main()
