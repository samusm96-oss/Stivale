#!/usr/bin/env python3
"""Sonda: tempi di risposta del Geoportale per l'ortofoto (dimensioni e layer diversi)."""
import time, urllib.request
B = "https://wms.pcn.minambiente.it/ogc?map=/ms_ogc/WMS_v1.3/raster/ortofoto_bn_88.map&SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&STYLES=&SRS=EPSG:4326&FORMAT=image/jpeg&BBOX=10.028365,44.969216,10.058835,44.987984"
for lay in ("OI.ORTOIMMAGINI.1988.32,OI.ORTOIMMAGINI.1988.33", "OI.ORTOIMMAGINI.1988.32"):
    for w, h in ((1600, 1000), (1200, 750), (800, 500)):
        for k in range(2):
            t = time.time()
            try:
                with urllib.request.urlopen(urllib.request.Request(f"{B}&LAYERS={lay}&WIDTH={w}&HEIGHT={h}", headers={"User-Agent": "Mozilla/5.0"}), timeout=120) as r:
                    n = len(r.read())
                print(lay[-2:] if "," not in lay else "32+33", w, h, f"{time.time()-t:.1f}s", n)
            except Exception as e:
                print(lay, w, h, "ERR", f"{time.time()-t:.1f}s", e)
