#!/usr/bin/env python3
"""Aggiorna i livelli "vivi" di Stivale direttamente dalle fonti ufficiali.

- carburanti: anagrafica impianti e prezzi alle 8 del MIMIT (pubblicati ogni mattina)
- terremoti:  eventi M >= 2 degli ultimi 30 giorni dal servizio FDSN dell'INGV
- incendi:    incendi e anomalie termiche degli ultimi 7 giorni dai satelliti VIIRS (NASA FIRMS)
- rinnovabili: impianti e potenza per comune dall'Atlaimpianti del GSE (scaricato solo
  quando il GSE aggiorna il livello)

Solo libreria standard: gira su GitHub Actions senza installare nulla.
Se una fonte non risponde o restituisce un file sospetto, il file precedente resta
com'è e lo script esce comunque con successo: il sito non perde mai un livello.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
META = OUT / "meta.json"
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/stivale)"}
MIMIT = "https://www.mimit.gov.it/images/exportCSV/{}.csv"
INGV = "https://webservices.ingv.it/fdsnws/event/1/query?"


def get(url: str, timeout: int = 180) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def load_meta() -> dict:
    try:
        return json.loads(META.read_text())
    except Exception:
        return {}


# ---------------------------------------------------------------- carburanti
def parse_mimit(raw: bytes, min_lines: int) -> tuple[str, list[list[str]]]:
    text = raw.decode("utf-8", errors="replace")
    m = re.match(r"Estrazione del (\d{4}-\d{2}-\d{2})", text)
    if not m:
        raise ValueError(f"intestazione inattesa: {text[:60]!r}")
    lines = text.splitlines()
    if len(lines) < min_lines:
        raise ValueError(f"solo {len(lines)} righe, file sospetto")
    rows = [l.split("|") for l in lines[2:] if l.strip()]
    return m.group(1), rows


def build_carburanti(anag_raw: bytes, prezzi_raw: bytes) -> tuple[str, list[list]]:
    day, anag = parse_mimit(anag_raw, 15_000)
    day_p, prezzi = parse_mimit(prezzi_raw, 50_000)
    since = datetime.strptime(day_p, "%Y-%m-%d") - timedelta(days=30)
    want = {("Benzina", "1"): "b", ("Gasolio", "1"): "g", ("GPL", None): "gpl", ("Metano", None): "met"}
    best: dict[str, dict[str, float]] = {}
    for r in prezzi:
        if len(r) < 5:
            continue
        idi, fuel, price, self_, dt = r[:5]
        key = want.get((fuel, self_)) or want.get((fuel, None))
        if not key:
            continue
        try:
            p = float(price)
            if not (0.5 < p < 3.5) or datetime.strptime(dt.strip(), "%d/%m/%Y %H:%M:%S") < since:
                continue
        except ValueError:
            continue
        cur = best.setdefault(idi, {})
        if key not in cur or p < cur[key]:
            cur[key] = p
    out = []
    for r in anag:
        if len(r) < 10 or r[0] not in best:
            continue
        try:
            lat, lon = float(r[-2]), float(r[-1])
        except ValueError:
            continue
        if not (35.2 <= lat <= 47.2 and 6.5 <= lon <= 18.7):
            continue
        p = best[r[0]]
        brand = r[2].strip().replace("Pompe Bianche", "Pompa bianca")
        out.append([round(lat, 4), round(lon, 4), brand, r[3][:1], r[-4].strip().title(), r[-3].strip(),
                    *[f"{p[k]:.3f}" if k in p else "" for k in ("b", "g", "gpl", "met")]])
    if len(out) < 15_000:
        raise ValueError(f"solo {len(out)} impianti con prezzo")
    return day_p, out


def carburanti(meta: dict) -> None:
    try:
        anag = get(MIMIT.format("anagrafica_impianti_attivi"))
        prezzi = get(MIMIT.format("prezzo_alle_8"))
        day, rows = build_carburanti(anag, prezzi)
    except Exception as e:  # la fonte può essere giù o in ritardo
        print(f"carburanti: salto ({e})")
        return
    if meta.get("carburanti", {}).get("estrazione") == day:
        print(f"carburanti: estrazione {day} già presente")
        return
    with open(OUT / "carburanti.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["lat", "lon", "brand", "tipo", "comune", "prov", "b", "g", "gpl", "met"])
        w.writerows(rows)
    meta["carburanti"] = {"estrazione": day, "impianti": len(rows)}
    print(f"carburanti: {len(rows)} impianti, estrazione {day}")


# ---------------------------------------------------------------- terremoti
def build_terremoti(text: str) -> list[list]:
    rows = []
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        c = line.split("|")
        if len(c) < 13:
            continue
        rows.append([c[1][:16] + "Z", f"{float(c[2]):.3f}", f"{float(c[3]):.3f}", f"{float(c[4]):.1f}",
                     f"{float(c[10]):.1f}", c[9], c[12].strip()])
    return rows


def terremoti(meta: dict) -> None:
    now = datetime.now(timezone.utc).replace(microsecond=0)
    start = now - timedelta(days=30)
    q = {"starttime": start.strftime("%Y-%m-%dT%H:%M:%S"), "endtime": now.strftime("%Y-%m-%dT%H:%M:%S"),
         "minmag": 2, "minlat": 35, "maxlat": 48, "minlon": 6, "maxlon": 19.5, "format": "text", "orderby": "time"}
    try:
        text = get(INGV + urllib.parse.urlencode(q), timeout=90).decode("utf-8")
        rows = build_terremoti(text)
    except Exception as e:
        print(f"terremoti: salto ({e})")
        return
    if not rows:  # 30 giorni senza un M2 in Italia non succede: è un errore della fonte
        print("terremoti: risposta vuota, salto")
        return
    with open(OUT / "terremoti.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t", "lat", "lon", "depth", "mag", "mt", "luogo"])
        w.writerows(rows)
    meta["terremoti"] = {"da": start.isoformat().replace("+00:00", "Z"), "a": now.isoformat().replace("+00:00", "Z"), "eventi": len(rows)}
    print(f"terremoti: {len(rows)} eventi")


# ---------------------------------------------------------------- incendi (NASA FIRMS, VIIRS)
FIRMS = ["https://firms.modaps.eosdis.nasa.gov/data/active_fire/suomi-npp-viirs-c2/csv/SUOMI_VIIRS_C2_Europe_7d.csv",
         "https://firms.modaps.eosdis.nasa.gov/data/active_fire/noaa-20-viirs-c2/csv/J1_VIIRS_C2_Europe_7d.csv",
         "https://firms.modaps.eosdis.nasa.gov/data/active_fire/noaa-21-viirs-c2/csv/J2_VIIRS_C2_Europe_7d.csv"]


def italia_poligoni():
    """Anelli esterni delle regioni (lon/lat) dal TopoJSON del sito, per tenere solo i punti in Italia."""
    t = json.loads((OUT / "italia.topo.json").read_text())
    sc, tr = t["transform"]["scale"], t["transform"]["translate"]
    arcs = []
    for a in t["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in a:
            x += dx; y += dy
            pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
        arcs.append(pts)
    def ring(idx):
        out = []
        for i in idx:
            seg = arcs[i] if i >= 0 else arcs[~i][::-1]
            out.extend(seg if not out else seg[1:])
        return out
    rings = []
    for g in t["objects"]["reg"]["geometries"]:
        polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
        for poly in polys:
            r = ring(poly[0])
            xs, ys = [p[0] for p in r], [p[1] for p in r]
            rings.append((min(xs), min(ys), max(xs), max(ys), r))
    return rings


def dentro(lon, lat, rings):
    for x0, y0, x1, y1, r in rings:
        if not (x0 <= lon <= x1 and y0 <= lat <= y1):
            continue
        c, j = False, len(r) - 1
        for i in range(len(r)):
            xi, yi = r[i]; xj, yj = r[j]
            if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-15) + xi:
                c = not c
            j = i
        if c:
            return True
    return False


def incendi(meta: dict) -> None:
    rings, seen, rows, ok = italia_poligoni(), set(), [], 0
    for url in FIRMS:
        try:
            text = get(url, timeout=120).decode("utf-8")
            ok += 1
        except Exception as e:
            print(f"incendi: {url.rsplit('/', 1)[-1]} non disponibile ({e})")
            continue
        for r in csv.DictReader(io.StringIO(text)):
            try:
                lat, lon = float(r["latitude"]), float(r["longitude"])
            except (KeyError, ValueError):
                continue
            if not (35.2 <= lat <= 47.2 and 6.5 <= lon <= 18.7) or not dentro(lon, lat, rings):
                continue
            t = f"{r['acq_date']}T{r['acq_time'].zfill(4)[:2]}:{r['acq_time'].zfill(4)[2:]}Z"
            k = (round(lat, 3), round(lon, 3), t)
            if k in seen:
                continue
            seen.add(k)
            rows.append([f"{lat:.4f}", f"{lon:.4f}", t, r.get("frp", ""), (r.get("confidence") or "")[:1], r.get("daynight", "")])
    if not ok:
        print("incendi: nessuna fonte raggiungibile, salto")
        return
    rows.sort(key=lambda r: r[2], reverse=True)
    with open(OUT / "incendi.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["lat", "lon", "t", "frp", "conf", "dn"])
        w.writerows(rows)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    meta["incendi"] = {"a": now.isoformat().replace("+00:00", "Z"), "rilevamenti": len(rows)}
    print(f"incendi: {len(rows)} rilevamenti in Italia")


# ---------------------------------------------------------------- rinnovabili (GSE Atlaimpianti)
GSE = "https://services2.arcgis.com/pROHh69WvVijk4nR/ArcGIS/rest/services/Atlaimpianti_pulito/FeatureServer/0"
RIN_FIELDS = [("sol", "Solare_Num", "Solare_Pot"), ("eol", "Eolico_Num", "Eolico_Pot"), ("idro", "Idroel_Num", "Idroel_Pot"),
              ("geo", "Geotermoel", "Geotermo_1"), ("ter", "Termoel_Nu", "Termoel_Po"), ("alt", "Altro_Num", "Altro_Pot"),
              ("tot", "Totale_Num", "Totale_Pot")]


def rinnovabili(meta: dict) -> None:
    try:
        info = json.loads(get(GSE + "?f=json", timeout=60))
        edit = datetime.fromtimestamp(info["editingInfo"]["lastEditDate"] / 1000, timezone.utc).strftime("%Y-%m-%d")
    except Exception as e:
        print(f"rinnovabili: salto ({e})")
        return
    if meta.get("rinnovabili", {}).get("aggiornato") == edit and (OUT / "rinnovabili.csv").exists():
        print(f"rinnovabili: livello GSE del {edit} già presente")
        return
    fields = ["ISTAT_Alfa"] + [f for _, n, p in RIN_FIELDS for f in (n, p)]
    rows, offset = [], 0
    try:
        while True:
            q = {"where": "1=1", "outFields": ",".join(fields), "returnGeometry": "false", "orderByFields": "FID",
                 "resultOffset": offset, "resultRecordCount": 2000, "f": "json"}
            page = json.loads(get(GSE + "/query?" + urllib.parse.urlencode(q), timeout=120))
            feats = page.get("features", [])
            for f in feats:
                a = f["attributes"]
                code = str(a["ISTAT_Alfa"]).strip().zfill(8)[-6:]
                row = [code]
                for _, n, p in RIN_FIELDS:
                    row += [int(a.get(n) or 0), round(float(a.get(p) or 0), 1)]
                rows.append(row)
            if not page.get("exceededTransferLimit") or not feats:
                break
            offset += len(feats)
    except Exception as e:
        print(f"rinnovabili: salto ({e})")
        return
    if len(rows) < 7000:
        print(f"rinnovabili: solo {len(rows)} comuni, salto")
        return
    with open(OUT / "rinnovabili.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["c"] + [f"{k}_{x}" for k, _, _ in RIN_FIELDS for x in ("n", "kw")])
        w.writerows(sorted(rows))
    meta["rinnovabili"] = {"aggiornato": edit, "comuni": len(rows)}
    print(f"rinnovabili: {len(rows)} comuni, livello GSE del {edit}")


if __name__ == "__main__":
    meta = load_meta()
    which = sys.argv[1:] or ["carburanti", "terremoti", "incendi", "rinnovabili"]
    for step in which:
        globals()[step](meta)
    meta["generato"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n")
