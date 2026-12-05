#!/usr/bin/env python3
"""Qualità dell'aria quasi in tempo reale dalle stazioni italiane (EEA, dati "up-to-date" E2a).

Per PM10, PM2.5, NO2 e O3 scarica dal servizio di download dell'EEA i file delle stazioni italiane,
tiene le ultime 30 ore e calcola per ogni stazione:
  pm10, pm25  media delle ultime 24 ore (µg/m³)
  no2, o3     ultimo valore orario (µg/m³)
  t           ora dell'ultimo dato
Le coordinate vengono da site/data/aria_stazioni.csv, aggiornato dai metadati EEA quando il server
discomap risponde. Dati non validati: possono essere corretti dalle agenzie regionali (ARPA).
Richiede pyarrow.
"""
import csv, io, json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
import pyarrow.parquet as pq

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
API = "https://eeadmz1-downloads-api-appservice.azurewebsites.net/ParquetFile/urls"
META = "https://discomap.eea.europa.eu/map/fme/metadata/PanEuropean_metadata.csv"
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
POLL = {"PM10": "pm10", "PM2.5": "pm25", "NO2": "no2", "O3": "o3"}


def get(url, data=None, timeout=120):
    h = dict(UA, **({"Content-Type": "application/json"} if data else {}))
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout) as r:
        return r.read()


def aggiorna_metadati():
    """Prova a rinfrescare le coordinate dai metadati EEA (discomap); se non risponde, tiene il file esistente."""
    path = OUT / "aria_stazioni.csv"
    old = {r["staz"]: r for r in csv.DictReader(open(path))} if path.exists() else {}
    try:
        text = get(META, timeout=180).decode("utf-8", "replace")
    except Exception as e:
        print(f"metadati EEA non disponibili ({e}): uso {len(old)} stazioni in cache")
        return old
    rd = csv.reader(io.StringIO(text), delimiter="\t" if text.count("\t") > text.count(",") else ",")
    head = next(rd)
    ix = {k: head.index(k) for k in head}
    try:
        ic, ist, ila, ilo = ix["Countrycode"], ix["AirQualityStationEoICode"], ix["Latitude"], ix["Longitude"]
    except KeyError:
        print("metadati EEA in formato inatteso: uso la cache"); return old
    n = 0
    for r in rd:
        if len(r) <= max(ic, ist, ila, ilo) or r[ic] != "IT":
            continue
        s = r[ist]
        cur = old.get(s, {"staz": s, "comune": "", "prov": "", "tipo": ix.get("AirQualityStationType") is not None and r[ix["AirQualityStationType"]] or "",
                         "area": ix.get("AirQualityStationArea") is not None and r[ix["AirQualityStationArea"]] or ""})
        cur.update({"lat": r[ila], "lon": r[ilo], "fonte": "EEA"})
        old[s] = cur; n += 1
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, ["staz", "lat", "lon", "comune", "prov", "tipo", "area", "fonte"]); w.writeheader()
        for s in sorted(old):
            w.writerow({k: old[s].get(k, "") for k in w.fieldnames})
    print(f"metadati EEA: {n} righe italiane, {len(old)} stazioni")
    return old


def scarica(url, since):
    try:
        t = pq.read_table(io.BytesIO(get(url, timeout=90)), columns=["Samplingpoint", "Start", "Value", "Validity"]).to_pandas()
    except Exception as e:
        return None, str(e)
    t = t[(t.Start >= since) & (t.Validity > 0)]
    t["Value"] = t.Value.astype(float)
    t = t[t.Value >= 0]
    return t, None


def main():
    staz = aggiorna_metadati()
    end = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    since = (end - timedelta(hours=30)).replace(tzinfo=None)
    res = {}
    for pol, key in POLL.items():
        body = {"countries": ["IT"], "cities": [], "pollutants": [pol], "dataset": 1, "source": "Api",
                "dateTimeStart": (end - timedelta(hours=30)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "dateTimeEnd": end.strftime("%Y-%m-%dT%H:%M:%SZ"), "aggregationType": "hour", "email": ""}
        try:
            urls = get(API, json.dumps(body).encode()).decode("utf-8-sig").split()[1:]
        except Exception as e:
            print(f"{pol}: elenco file non disponibile ({e})"); continue
        err = 0
        with ThreadPoolExecutor(8) as ex:
            for t, e in ex.map(lambda u: scarica(u, since), urls):
                if t is None:
                    err += 1; continue
                if t.empty:
                    continue
                s = t.Samplingpoint.iloc[0].split("SPO.")[-1].split("_")[0]
                last = t.Start.max()
                if pol in ("PM10", "PM2.5"):
                    v = t[t.Start > last - timedelta(hours=24)].Value
                    if len(v) < 6:  # media giornaliera solo con abbastanza ore
                        continue
                    val = v.mean()
                else:
                    val = t[t.Start == last].Value.iloc[0]
                r = res.setdefault(s, {})
                if key not in r or last > r["_t" + key]:
                    r[key], r["_t" + key] = val, last
        print(f"{pol}: {len(urls)} file, {err} non scaricati")
    rows, senza = [], 0
    for s, r in res.items():
        m = staz.get(s)
        if not m or not m.get("lat"):
            senza += 1; continue
        t = max(v for k, v in r.items() if k.startswith("_t"))
        if t < (end - timedelta(hours=12)).replace(tzinfo=None):
            continue  # stazione ferma: niente dati nelle ultime 12 ore
        rows.append([s, m["lat"], m["lon"], m.get("comune", ""), m.get("prov", ""), m.get("tipo", ""), m.get("area", "")] +
                    [f"{r[k]:.1f}" if k in r else "" for k in POLL.values()] + [(t + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%MZ")])
    print(f"stazioni con dati recenti: {len(rows)}; senza coordinate: {senza}")
    if len(rows) < 50:
        sys.exit("troppe poche stazioni: tengo il file precedente")
    with open(OUT / "aria.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["staz", "lat", "lon", "comune", "prov", "tipo", "area", "pm10", "pm25", "no2", "o3", "t"]); w.writerows(sorted(rows))
    mp = OUT / "meta.json"
    meta = json.loads(mp.read_text())
    meta["aria"] = {"a": end.strftime("%Y-%m-%dT%H:%M:%SZ"), "stazioni": len(rows)}
    mp.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
