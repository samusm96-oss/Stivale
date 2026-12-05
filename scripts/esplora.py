#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura). Lanciata a mano dalla Action "Esplora fonti"."""
import json, time, urllib.request

UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def get(url, data=None, headers=None, n=600):
    req = urllib.request.Request(url, data=data, headers=dict(UA, **(headers or {})))
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            body = r.read()
            print(f"OK {r.status} {len(body)}B {url[:150]}")
            print("  ", body[:n].decode("utf-8", "replace").replace("\n", " | ")[:n])
            return body
    except Exception as e:
        print(f"ERR {url[:150]} -> {e}")


api = "https://eeadmz1-downloads-api-appservice.azurewebsites.net/"
sw = json.loads(get(api + "swagger/v1/swagger.json", n=0))
for p in ["/City/GetCountryCitySpos", "/List", "/DownloadSummary"]:
    print(p, json.dumps(sw["paths"][p])[:700])
print(json.dumps(sw.get("components", {}).get("schemas", {}))[:2500])
get(api + "City/GetCountryCitySpos", json.dumps({"countries": ["IT"], "cities": []}).encode(), {"Content-Type": "application/json"})
get(api + "List", json.dumps({"countries": ["IT"], "cities": [], "pollutants": ["PM10"], "dataset": 1}).encode(), {"Content-Type": "application/json"})
for m in ["https://discomap.eea.europa.eu/App/AQViewer/download?fqn=Airquality_Dissem.b2g.SamplingPoints&f=csv",
          "https://discomap.eea.europa.eu/map/fme/metadata/PanEuropean_metadata.csv",
          "https://discomap.eea.europa.eu/arcgis/rest/services/Air/AQeReporting_SamplingPoints/MapServer?f=json",
          "https://airindex.eea.europa.eu/AQI/index.html"]:
    get(m)
