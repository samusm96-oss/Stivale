#!/usr/bin/env python3
"""Aree protette (EUAP) e siti Natura 2000 (SIC/ZSC e ZPS) -> site/data/aree_protette.json

Fonte: cartografia ufficiale del Ministero dell'Ambiente (Elenco ufficiale delle aree protette, siti Natura 2000)
nella copia pubblicata come servizio cartografico aperto dal GSE (ArcGIS Online, servizi Aree_EUAP, SIC, ZPS).
Le geometrie vengono semplificate (circa 150 m) per stare in un file leggero; servono per la mappa, non per
verifiche catastali. Calcola anche la quota di territorio coperta (unione delle aree, senza doppi conteggi).
"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
G = "https://services2.arcgis.com/pROHh69WvVijk4nR/ArcGIS/rest/services/"
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return json.loads(r.read())
        except Exception as e:
            print("  tentativo", i + 1, e)
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def ha(v):
    try:
        return round(float(str(v).replace(",", ".")))
    except (TypeError, ValueError):
        return 0


def scarica(servizio, campi):
    meta = get(G + servizio + "/FeatureServer/0?f=json")
    feats, off = [], 0
    while True:
        q = urllib.parse.urlencode({"where": "1=1", "outFields": ",".join(campi), "outSR": 4326, "f": "geojson",
                                    "maxAllowableOffset": 0.0015, "geometryPrecision": 4,
                                    "resultOffset": off, "resultRecordCount": 200, "orderByFields": "FID"})
        j = get(G + servizio + "/FeatureServer/0/query?" + q)
        f = j.get("features", [])
        feats += f
        if len(f) < 200:
            break
        off += 200
    print(servizio, len(feats), "aree, dati del", time.strftime("%Y-%m-%d", time.gmtime(meta["editingInfo"]["dataLastEditDate"] / 1000)))
    return feats, meta["editingInfo"]["dataLastEditDate"]


def italia_terra():
    """Poligoni delle regioni dal TopoJSON del sito (decodifica degli archi quantizzati)."""
    t = json.loads((OUT / "italia.topo.json").read_text())
    sc, tr = t["transform"]["scale"], t["transform"]["translate"]
    arcs = []
    for a in t["arcs"]:
        x = y = 0; pts = []
        for dx, dy in a:
            x += dx; y += dy
            pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
        arcs.append(pts)
    def ring(ids):
        out = []
        for i in ids:
            seg = arcs[i] if i >= 0 else arcs[~i][::-1]
            out += seg if not out else seg[1:]
        return out
    polys = []
    for g in t["objects"]["reg"]["geometries"]:
        parts = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
        for p in parts:
            polys.append({"type": "Polygon", "coordinates": [ring(r) for r in p]})
    return polys


def gia_aggiornato():
    meta = json.loads((OUT / "meta.json").read_text()).get("aree_protette", {})
    try:
        d = max(get(G + s + "/FeatureServer/0?f=json")["editingInfo"]["dataLastEditDate"] for s in ("Aree_EUAP", "SIC", "ZPS"))
    except Exception:
        return False
    return meta.get("dati") == time.strftime("%Y-%m-%d", time.gmtime(d / 1000)) and (OUT / "aree_protette.json").exists()


def main():
    if "--forza" not in sys.argv and gia_aggiornato():
        print("aree protette: il servizio non è cambiato, non riscarico"); return
    eu, d1 = scarica("Aree_EUAP", ["CODICE_ARE", "TIPO", "NOME_GAZZE", "ENTE_GESTO", "AREA_HA", "SUPERFICIE", "SUPERFIC_1"])
    sic, d2 = scarica("SIC", ["CODICE", "TIPO_SITO", "DENOMINAZI", "HECTARES", "SIC_ZSC"])
    zps, d3 = scarica("ZPS", ["CODICE", "TIPO_SITO", "DENOMINAZI", "HECTARES"])
    tipi = {}
    for f in eu:
        tipi[f["properties"].get("TIPO")] = tipi.get(f["properties"].get("TIPO"), 0) + 1
    print("tipi EUAP:", tipi)
    print("esempio SIC:", sic[0]["properties"] if sic else None)
    out, visti = [], {}
    for f in eu:
        p = f["properties"]
        if not f.get("geometry"):
            continue
        out.append({"type": "Feature", "geometry": f["geometry"], "properties": {
            "g": "e", "t": (p.get("TIPO") or "").strip(), "n": (p.get("NOME_GAZZE") or "").strip(),
            "c": p.get("CODICE_ARE"), "eg": (p.get("ENTE_GESTO") or "").strip()[:80], "ha": ha(p.get("AREA_HA"))}})
    # Natura 2000: un sito può essere sia SIC/ZSC sia ZPS (tipo C) e comparire in entrambi i servizi: lo tengo una volta
    for src, fs in (("s", sic), ("z", zps)):
        for f in fs:
            p = f["properties"]
            if not f.get("geometry"):
                continue
            k = p.get("CODICE")
            if k in visti:
                visti[k]["properties"]["k"] = "c"
                continue
            o = {"type": "Feature", "geometry": f["geometry"], "properties": {
                "g": "n", "k": "c" if p.get("TIPO_SITO") == "C" else src, "n": (p.get("DENOMINAZI") or "").strip().title(),
                "c": k, "ha": ha(p.get("HECTARES"))}}
            visti[k] = o
            out.append(o)
    stat = {}
    try:
        from shapely.geometry import shape
        from shapely.ops import unary_union, transform
        from pyproj import Transformer
        tr = Transformer.from_crs(4326, 3035, always_xy=True).transform
        geom = lambda fs: unary_union([transform(tr, shape(f["geometry"]).buffer(0)) for f in fs])
        e, n = geom([f for f in out if f["properties"]["g"] == "e"]), geom([f for f in out if f["properties"]["g"] == "n"])
        tot = unary_union([e, n])
        terra = unary_union([transform(tr, shape(g).buffer(0)) for g in italia_terra()])
        stat = {"euap_km2": round(e.area / 1e6), "natura_km2": round(n.area / 1e6), "totale_km2": round(tot.area / 1e6),
                "terra_km2": round(terra.area / 1e6), "protetta_terra_km2": round(tot.intersection(terra).area / 1e6),
                "euap_terra_km2": round(e.intersection(terra).area / 1e6), "natura_terra_km2": round(n.intersection(terra).area / 1e6)}
        print("superfici (km², a terra e a mare):", stat)
    except Exception as ex:
        print("superfici non calcolate:", ex)
    if len(out) < 2500:
        sys.exit("troppe poche aree, non salvo")
    (OUT / "aree_protette.json").write_text(json.dumps({"type": "FeatureCollection", "features": out}, separators=(",", ":"), ensure_ascii=False))
    mp = OUT / "meta.json"
    meta = json.loads(mp.read_text())
    meta["aree_protette"] = dict(stat, euap=sum(1 for f in out if f["properties"]["g"] == "e"),
                                 natura=sum(1 for f in out if f["properties"]["g"] == "n"),
                                 dati=time.strftime("%Y-%m-%d", time.gmtime(max(d1, d2, d3) / 1000)), tipi=tipi)
    mp.write_text(json.dumps(meta, ensure_ascii=False))
    print(meta["aree_protette"], (OUT / "aree_protette.json").stat().st_size, "byte")


if __name__ == "__main__":
    main()
