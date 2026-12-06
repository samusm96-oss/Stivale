#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura)."""
import json, re, urllib.request

UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def get(url, n=600, show=True):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
            b = r.read()
            print(f"OK {r.status} {len(b)}B {r.headers.get('Content-Type')} {url[:160]}")
            if show:
                print("  ", b[:n].decode("utf-8", "replace").replace("\n", " | "))
            return b
    except Exception as e:
        print(f"ERR {url[:160]} -> {e}")


G = "https://services2.arcgis.com/pROHh69WvVijk4nR/ArcGIS/rest/services/"
for s in ["Aree_EUAP", "SIC", "ZPS"]:
    b = get(G + s + "/FeatureServer/0?f=json", show=False)
    if b:
        j = json.loads(b)
        print(s, j.get("name"), j.get("geometryType"), j.get("editingInfo"), [f["name"] for f in j.get("fields", [])], j.get("description", "")[:300], j.get("copyrightText"))
    get(G + s + "/FeatureServer/0/query?where=1%3D1&returnCountOnly=true&f=json")
    get(G + s + "/FeatureServer/0/query?where=1%3D1&outFields=*&returnGeometry=false&resultRecordCount=2&f=json", n=900)
print("== Salute: sitemap filtrata")
t = get("https://www.dati.salute.gov.it/sitemap-0.xml", show=False).decode()
for u in sorted(set(re.findall(r"<loc>([^<]+)</loc>", t))):
    if re.search(r"posti-letto|medic|pediatr|pronto|guardia|struttur|ospedal|asl|ricovero", u):
        print("  ", u)
