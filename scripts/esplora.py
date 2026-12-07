#!/usr/bin/env python3
"""Sonde: acque di balneazione (EEA)."""
import json, re, urllib.request
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def get(u, n=600, show=True):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120) as r:
            b = r.read(); print("OK", len(b), r.headers.get("Content-Type"), u[:150])
            if show: print("  ", b[:n].decode("utf-8", "replace").replace("\n", " | "))
            return b
    except Exception as e:
        print("ERR", u[:150], e)


for u in ["https://water.discomap.eea.europa.eu/arcgis/rest/services/BathingWater?f=json",
          "https://water.discomap.eea.europa.eu/arcgis/rest/services?f=json",
          "https://sdi.eea.europa.eu/catalogue/srv/api/records/30e5d599-6bc1-408d-9e65-a10e433b81ef/formatters/json"]:
    b = get(u, 1500)
q = '{"query":{"query_string":{"query":"\\"Status of bathing water, 2025\\""}},"size":5,"_source":["resourceTitleObject","link"]}'
req = urllib.request.Request("https://sdi.eea.europa.eu/catalogue/srv/api/search/records/_search", data=q.encode(), headers=dict(UA, **{"Content-Type": "application/json", "Accept": "application/json"}))
try:
    j = json.loads(urllib.request.urlopen(req, timeout=60).read())
    for h in j["hits"]["hits"]:
        print(h["_id"], h["_source"].get("resourceTitleObject", {}).get("default"))
        for l in h["_source"].get("link", [])[:8]:
            print("    ", l.get("urlObject", {}).get("default"), l.get("protocol"))
except Exception as e:
    print("search ERR", e)
