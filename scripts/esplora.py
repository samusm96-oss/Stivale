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


print("== GSE ArcGIS servizi")
b = get("https://services2.arcgis.com/pROHh69WvVijk4nR/ArcGIS/rest/services?f=json", show=False)
if b:
    for s in json.loads(b).get("services", []):
        if re.search(r"euap|sic|zps|natura|protett|parc|zsc", s["name"], re.I):
            print("  ", s["name"], s["type"])
print("== EEA Natura 2000 / CDDA")
get("https://bio.discomap.eea.europa.eu/arcgis/rest/services/ProtectedSites/Natura2000Sites/MapServer?f=json", n=500)
get("https://bio.discomap.eea.europa.eu/arcgis/rest/services/ProtectedSites?f=json", n=800)
print("== Salute: dataset ospedali/posti letto")
t = get("https://www.dati.salute.gov.it/sitemap-0.xml", show=False)
if t:
    for u in sorted(set(re.findall(r"<loc>([^<]+)</loc>", t.decode())))[:400]:
        if re.search(r"dataset", u):
            print("  ", u)
for i in [5, 18, 19, 20, 96, 97, 98]:
    h = get(f"https://www.dati.salute.gov.it/dati/dettaglioDataset.jsp?menu=dati&idPag={i}", show=False)
    if h:
        h = h.decode("utf-8", "replace")
        tt = re.search(r"<title[^>]*>([^<]+)", h)
        print("  ", i, tt.group(1) if tt else "", sorted(set(re.findall(r"/sites/default/files/opendata/[^\"']+\.csv", h)))[:3])
