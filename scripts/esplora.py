#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura): feed treni BusOne."""
import json, urllib.request

H = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)",
     "X-BusOne-Client": "Stivale (https://samusm96-oss.github.io/Stivale/)", "X-BusOne-Use": "mappa open data non commerciale",
     "Origin": "https://samusm96-oss.github.io"}
B = "https://proxy.busone.app/trenitalia/"
for p in ["status", "gtfs-rt/vehicle-positions.json", "gtfs-rt/trip-updates.json"]:
    try:
        with urllib.request.urlopen(urllib.request.Request(B + p, headers=H), timeout=120) as r:
            b = r.read()
            print("OK", p, len(b), "B", {k: v for k, v in r.headers.items() if k.lower().startswith(("access-control", "content-type", "cache", "warning", "content-encoding"))})
            t = b.decode("utf-8", "replace")
            print("  ", t[:1500].replace("\n", " "))
            try:
                j = json.loads(t)
                e = j.get("entity") or j.get("entities") or []
                print("   entità:", len(e)); print("   esempio:", json.dumps(e[len(e) // 2])[:1500] if e else "")
            except Exception as ex:
                print("   non json", ex)
    except Exception as e:
        print("ERR", p, e)
req = urllib.request.Request(B + "gtfs-rt/vehicle-positions.json", method="OPTIONS", headers=dict(H, **{
    "Access-Control-Request-Method": "GET", "Access-Control-Request-Headers": "x-busone-client,x-busone-use"}))
try:
    with urllib.request.urlopen(req, timeout=60) as r:
        print("PREFLIGHT", r.status, {k: v for k, v in r.headers.items() if k.lower().startswith("access-control")})
except Exception as e:
    print("PREFLIGHT ERR", e)
