#!/usr/bin/env python3
"""Rischio frane e alluvioni per comune (ISPRA, piattaforma IdroGEO) -> site/data/idrogeo.csv

Fonte: indicatori di rischio ISPRA (Mosaicature nazionali di pericolosità per frane e alluvioni), CC BY 4.0,
letti dall'API pubblica della piattaforma IdroGEO (/api/pir/comuni/<codice>), un comune alla volta e con
poche richieste in parallelo: gli indicatori cambiano ogni qualche anno, quindi lo script gira di rado.
Colonne: c, fr (% residenti in aree a pericolosità da frana elevata e molto elevata P3+P4),
al (% residenti in aree a pericolosità idraulica media P2), frn, aln (residenti), afr, aal (% superficie).
"""
import csv, json, re, sys, time, unicodedata, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
API = "https://idrogeo.isprambiente.it/api/pir"
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return json.loads(r.read())
        except Exception as e:
            if i == tries - 1:
                print("  errore", url, e); return None
            time.sleep(3 * (i + 1))


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s.split("/")[0])


def uno(uid):
    time.sleep(0.15)
    return get(f"{API}/comuni/{uid}")


def main():
    elenco = get(f"{API}/comuni")
    print("comuni IdroGEO:", len(elenco))
    italia = get(f"{API}/italia") or {}
    with ThreadPoolExecutor(4) as ex:
        dati = [d for d in ex.map(uno, [e["uid"] for e in elenco]) if d]
    print("letti:", len(dati))
    topo = json.loads((OUT / "italia.topo.json").read_text())
    geo = {g["properties"]["c"]: g["properties"] for g in topo["objects"]["comuni"]["geometries"]}
    byname = {}
    for c, g in geo.items():
        byname.setdefault((g["rc"], norm(g["n"])), []).append(c)
    out, persi = {}, 0
    for d in dati:
        c = f"{int(d['pro_com']):06d}"
        if c not in geo:
            cand = byname.get((f"{int(d['cod_reg']):02d}", norm(d["nome"])), [])
            if len(cand) != 1:
                persi += 1; continue
            c = cand[0]
        f = lambda k, n=1: (f"{float(d[k]):.{n}f}" if d.get(k) is not None else "")
        out[c] = [c, f("popfrp3p4p"), f("popidp2_p"), f("popfr_p3p4", 0), f("pop_idr_p2", 0), f("ar_frp3p4p"), f("aridp2_p")]
    print("in mappa:", len(out), "non abbinati:", persi, "comuni in mappa senza dato:", len(set(geo) - set(out)))
    if len(out) < 7000:
        sys.exit("troppi pochi comuni, non salvo")
    with open(OUT / "idrogeo.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["c", "fr", "al", "frn", "aln", "afr", "aal"])
        w.writerows(sorted(out.values()))
    mp = OUT / "meta.json"
    meta = json.loads(mp.read_text())
    meta["idrogeo"] = {"comuni": len(out), "letto": time.strftime("%Y-%m-%d"),
                       "pop_frane": italia.get("popfr_p3p4"), "pop_frane_p": italia.get("popfrp3p4p"),
                       "pop_alluvioni": italia.get("pop_idr_p2"), "pop_alluvioni_p": italia.get("popidp2_p")}
    mp.write_text(json.dumps(meta, ensure_ascii=False))
    print(meta["idrogeo"])


if __name__ == "__main__":
    main()
