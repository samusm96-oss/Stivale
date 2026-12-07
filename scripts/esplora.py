#!/usr/bin/env python3
"""Sonde: intestazioni dei file studenti MIM."""
import urllib.request
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
M = "https://dati.istruzione.it/opendata/opendata/catalogo/elements1/"
for f in ["ALUCORSOINDCLASTA20242520250831.csv", "ALUITASTRACITSTA20242520250831.csv", "ALUCORSOINDCLAPAR20242520250831.csv", "INFANZIACLASTA20242520250831.csv"]:
    try:
        with urllib.request.urlopen(urllib.request.Request(M + f, headers=UA), timeout=180) as r:
            t = r.read().decode("utf-8", "replace").splitlines()
            print(f, len(t)); print("  " + "\n  ".join(t[:3]))
    except Exception as e:
        print("ERR", f, e)
