#!/usr/bin/env python3
"""Farmacie attive (Ministero della Salute, open data "Farmacie", IODL 2.0) -> site/data/farmacie.csv

Il file del Ministero contiene anche le farmacie chiuse: si tengono solo quelle senza data di fine validità.
Le coordinate sono quelle dichiarate nel dataset: chi non le ha (o le ha fuori dall'Italia) viene contato e
lasciato fuori dalla mappa. Colonne: lat, lon, nome, comune, prov, tipo (o ordinaria, r rurale, d dispensario...).
"""
import csv, io, json, re, sys, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
PAG = "https://www.dati.salute.gov.it/dati/dettaglioDataset.jsp?menu=dati&idPag=5"
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=240) as r:
        return r.read()


def num(s):
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return None


def main():
    pag = get(PAG).decode("utf-8", "replace")
    files = sorted(set(re.findall(r'/sites/default/files/opendata/FRM_FARMA_5_(\d{8})\.csv', pag)))
    if not files:
        sys.exit("link al CSV non trovato nella pagina del dataset")
    d = files[-1]
    t = get(f"https://www.dati.salute.gov.it/sites/default/files/opendata/FRM_FARMA_5_{d}.csv").decode("utf-8", "replace")
    rows = list(csv.DictReader(io.StringIO(t), delimiter=";"))
    attive = [r for r in rows if r["data_fine_validita"].strip() in ("-", "")]
    out, senza, tipi = [], 0, {}
    for r in attive:
        la, lo = num(r["latitudine"]), num(r["longitudine"])
        if la and lo and la < lo and 6 < la < 19 and 35 < lo < 48:  # lat e lon invertite
            la, lo = lo, la
        if not (la and lo and 35.4 < la < 47.2 and 6.5 < lo < 18.7):
            senza += 1
            continue
        tp = r["descrizione_tipologia"].strip()
        tipi[tp] = tipi.get(tp, 0) + 1
        out.append([f"{la:.5f}", f"{lo:.5f}", r["descrizione_farmacia"].strip().title()[:70],
                    r["comune"].strip().title(), r["sigla_provincia"].strip(), tp[:1].lower()])
    print(f"righe {len(rows)}, attive {len(attive)}, in mappa {len(out)}, senza coordinate valide {senza}", tipi)
    if len(out) < 15000:
        sys.exit("troppe poche farmacie, non salvo")
    with open(OUT / "farmacie.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["lat", "lon", "nome", "comune", "prov", "tipo"])
        w.writerows(out)
    mp = OUT / "meta.json"
    meta = json.loads(mp.read_text())
    meta["farmacie"] = {"estrazione": f"{d[:4]}-{d[4:6]}-{d[6:]}", "attive": len(attive), "in_mappa": len(out),
                        "senza_coordinate": senza, "tipi": tipi}
    mp.write_text(json.dumps(meta, ensure_ascii=False))
    print(meta["farmacie"])


if __name__ == "__main__":
    main()
