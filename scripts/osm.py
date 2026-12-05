#!/usr/bin/env python3
"""Livelli da OpenStreetMap (Overpass API): stazioni ferroviarie, aeroporti, porti, ospedali.

Gira una volta al mese nella Action "Dati annuali" (questi luoghi cambiano poco).
Prova più server Overpass e, se uno non risponde, il file precedente resta.
Dati © OpenStreetMap contributors, licenza ODbL.
"""
import csv, json, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
SERVERS = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter",
           "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
AREA = 'area["ISO3166-1"="IT"][admin_level=2]->.it;'

LIVELLI = {
    "stazioni": ('nwr["railway"="station"]["station"!~"subway|light_rail|monorail|funicular|tram"]["usage"!="tourism"](area.it);',
                 ["name", "operator", "railway:ref"]),
    "aeroporti": ('nwr["aeroway"="aerodrome"]["iata"](area.it);', ["name", "iata", "icao", "aerodrome:type"]),
    "porti": ('nwr["harbour"="yes"]["seamark:type"!="harbour"]["name"](area.it);nwr["industrial"="port"]["name"](area.it);'
              'nwr["landuse"="port"]["name"](area.it);', ["name", "harbour:category", "operator"]),
    "ospedali": ('nwr["amenity"="hospital"]["name"](area.it);', ["name", "operator", "operator:type", "emergency", "beds"]),
}


def overpass(q):
    data = urllib.parse.urlencode({"data": f"[out:json][timeout:180];{AREA}({q});out center tags;"}).encode()
    last = None
    for url in SERVERS:
        for tent in range(2):
            try:
                req = urllib.request.Request(url, data=data, headers=UA)
                with urllib.request.urlopen(req, timeout=240) as r:
                    return json.loads(r.read())["elements"]
            except Exception as e:
                last = e
                print(f"  {url.split('/')[2]}: {e}")
                time.sleep(20 * (tent + 1))
    raise RuntimeError(last)


def main(which, forza=False):
    meta_p = OUT / "meta.json"
    meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
    osm = meta.setdefault("osm", {})
    ult = osm.get("aggiornato")
    if ult and not forza and (datetime.now(timezone.utc).date() - datetime.strptime(ult, "%Y-%m-%d").date()).days < 28:
        print(f"OpenStreetMap aggiornato il {ult}: riscarico dopo 28 giorni")
        return
    for k in which:
        q, tags = LIVELLI[k]
        print(k)
        try:
            els = overpass(q)
        except Exception as e:
            print(f"{k}: salto ({e})")
            continue
        rows, seen = [], set()
        for e in els:
            lat = e.get("lat") or e.get("center", {}).get("lat")
            lon = e.get("lon") or e.get("center", {}).get("lon")
            t = e.get("tags", {})
            if lat is None or not t.get("name") or t["name"].strip().isdigit():
                continue
            key = (t["name"].lower(), round(lat, 2), round(lon, 2))
            if key in seen:  # stesso luogo mappato come nodo e come area
                continue
            seen.add(key)
            rows.append([f"{lat:.5f}", f"{lon:.5f}"] + [t.get(x, "")[:80] for x in tags])
        if len(rows) < 10:
            print(f"{k}: solo {len(rows)} elementi, salto")
            continue
        rows.sort(key=lambda r: r[2])
        with open(OUT / f"{k}.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["lat", "lon"] + [x.replace(":", "_") for x in tags])
            w.writerows(rows)
        osm[k] = len(rows)
        print(f"{k}: {len(rows)}")
        time.sleep(10)
    osm["aggiornato"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--forza"]
    main(args or list(LIVELLI), forza="--forza" in sys.argv)
