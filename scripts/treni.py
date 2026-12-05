#!/usr/bin/env python3
"""Livello "Treni": stazioni e rete Trenitalia per numero di treni in un giorno feriale.

Fonte: orario ufficiale Trenitalia in NeTEx pubblicato sul National Access Point (NAP),
convertito in GTFS e aggiornato ogni lunedì dal progetto github.com/deryclem/trenitalia-gtfs (CC BY 4.0).

Produce:
  site/data/treni_stazioni.csv  stazione, coordinate, treni al giorno (totale, Frecce, Intercity, regionali)
  site/data/treni_rete.json     tratte della rete con il numero di treni al giorno che le percorrono
  meta.json, chiave "treni"
"""
import csv, io, json, sys, urllib.request, zipfile
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
URL = "https://github.com/deryclem/trenitalia-gtfs/raw/main/gtfs-trenitalia.zip"
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
CAT = {"FR": "av", "FA": "av", "FB": "av", "IC": "ic", "ICN": "ic", "EC": "ic", "EN": "ic", "EXP": "ic"}
GRID = 0.01  # ~1 km: le forme delle corse sono ridotte a una griglia per sommare i treni sulle stesse tratte


def leggi(z, name):
    return csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig"))


def main(path=None):
    raw = open(path, "rb").read() if path else urllib.request.urlopen(urllib.request.Request(URL, headers=UA), timeout=300).read()
    z = zipfile.ZipFile(io.BytesIO(raw))
    info = next(leggi(z, "feed_info.txt"))
    start = datetime.strptime(info["feed_start_date"], "%Y%m%d").date()
    # giorno di riferimento: il primo mercoledì da oggi (o dall'inizio del feed) che non sia festivo
    d = max(date.today(), start) + timedelta(days=1)
    while d.weekday() != 2 or (d.month, d.day) in {(12, 8), (12, 25), (12, 26), (1, 1), (1, 6)}:
        d += timedelta(days=1)
    ds, dow = d.strftime("%Y%m%d"), ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"][d.weekday()]
    attivi = {c["service_id"] for c in leggi(z, "calendar.txt") if c[dow] == "1" and c["start_date"] <= ds <= c["end_date"]}
    for c in leggi(z, "calendar_dates.txt"):
        if c["date"] == ds:
            (attivi.add if c["exception_type"] == "1" else attivi.discard)(c["service_id"])
    rail = {r["route_id"]: r["route_short_name"].split("_")[-1] for r in leggi(z, "routes.txt") if r["route_type"] == "2"}
    trips = {t["trip_id"]: (rail[t["route_id"]], t["shape_id"]) for t in leggi(z, "trips.txt") if t["route_id"] in rail and t["service_id"] in attivi}
    print(f"giorno di riferimento {d}: {len(trips)} treni")

    stops, parent = {}, {}
    for s in leggi(z, "stops.txt"):
        if s["location_type"] == "1":
            stops[s["stop_id"]] = s
        elif s["parent_station"]:
            parent[s["stop_id"]] = s["parent_station"]
    per = defaultdict(Counter)
    visti = set()
    for st in leggi(z, "stop_times.txt"):
        t = trips.get(st["trip_id"])
        if not t:
            continue
        p = parent.get(st["stop_id"], st["stop_id"])
        if (st["trip_id"], p) in visti:
            continue
        visti.add((st["trip_id"], p))
        per[p]["tot"] += 1
        per[p][CAT.get(t[0], "reg")] += 1
    rows = []
    for p, c in per.items():
        s = stops.get(p)
        if not s:
            continue
        code = s["stop_code"]
        rows.append([s["stop_name"].title(), f"{float(s['stop_lat']):.5f}", f"{float(s['stop_lon']):.5f}", c["tot"], c["av"], c["ic"], c["reg"],
                     "S" + code[-5:] if code.startswith("83") else ""])
    rows.sort(key=lambda r: -r[3])
    with open(OUT / "treni_stazioni.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["nome", "lat", "lon", "treni", "av", "ic", "reg", "vt"]); w.writerows(rows)

    # rete: treni al giorno per tratta (forma della corsa su griglia di ~1 km)
    nshape = Counter(sh for _, sh in trips.values() if sh)
    pts = defaultdict(list)
    for r in leggi(z, "shapes.txt"):
        if r["shape_id"] in nshape:
            pts[r["shape_id"]].append((int(r["shape_pt_sequence"]), round(float(r["shape_pt_lon"]) / GRID), round(float(r["shape_pt_lat"]) / GRID)))
    edges = Counter()
    for sh, p in pts.items():
        p.sort()
        cells = []
        for _, x, y in p:
            if cells:
                px, py = cells[-1]
                k = max(abs(x - px), abs(y - py))
                if k > 40:  # buco nella forma (oltre ~40 km): non disegno una retta inventata
                    cells.append(None)
                elif k > 1:  # punti lontani: riempio la griglia lungo il segmento
                    cells += [(round(px + (x - px) * i / k), round(py + (y - py) * i / k)) for i in range(1, k)]
            if not cells or cells[-1] != (x, y):
                cells.append((x, y))
        for a, b in set(zip(cells, cells[1:])):
            if a is None or b is None or a == b:
                continue
            edges[(a, b) if a < b else (b, a)] += nshape[sh]
    seg = [[round(a[0] * GRID, 3), round(a[1] * GRID, 3), round(b[0] * GRID, 3), round(b[1] * GRID, 3), n] for (a, b), n in edges.items()]
    (OUT / "treni_rete.json").write_text(json.dumps(seg, separators=(",", ":")))
    print(f"stazioni {len(rows)}, tratte {len(seg)}")

    mp = OUT / "meta.json"
    meta = json.loads(mp.read_text()) if mp.exists() else {}
    meta["treni"] = {"giorno": d.isoformat(), "treni": len(trips), "stazioni": len(rows),
                     "orario": info.get("feed_version", ""), "validita": [info["feed_start_date"], info["feed_end_date"]]}
    mp.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n")
    print("meta:", meta["treni"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
