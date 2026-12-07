#!/usr/bin/env python3
"""Sonda: perché l'ortofoto 1988 di Busseto non si carica nel browser?"""
import math, os, urllib.request
os.makedirs("ext/esplora", exist_ok=True)
lon, lat = 10.0436, 44.9786
PCN = "https://wms.pcn.minambiente.it/ogc?map=/ms_ogc/WMS_v1.3/raster/{m}.map&SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&STYLES=&SRS=EPSG:4326&FORMAT=image/jpeg&LAYERS=OI.ORTOIMMAGINI.{y}.32,OI.ORTOIMMAGINI.{y}.33&BBOX={b}&WIDTH={w}&HEIGHT={h}"
for W in (1000, 1600, 2152):
    H = round(W * 10 / 16); km = 2.4
    dx = km / (111.32 * math.cos(lat * math.pi / 180)) / 2; dy = km * H / W / 110.57 / 2
    b = f"{lon-dx:.6f},{lat-dy:.6f},{lon+dx:.6f},{lat+dy:.6f}"
    for m, y in (("ortofoto_bn_88", 1988), ("ortofoto_bn_94", 1994), ("ortofoto_colore_06", 2006)):
        for hd in ({"User-Agent": "Mozilla/5.0 Chrome/131"}, {"User-Agent": "Mozilla/5.0 Chrome/131", "Referer": "https://samusm96-oss.github.io/"}):
            u = PCN.format(m=m, y=y, b=b, w=W, h=H)
            try:
                with urllib.request.urlopen(urllib.request.Request(u, headers=hd), timeout=90) as r:
                    d = r.read(); ct = r.headers.get("Content-Type")
                    print(W, y, "referer" if "Referer" in hd else "-", r.status, ct, len(d), d[:160] if "image" not in (ct or "") else "")
                    if "image" in (ct or "") and W == 1000 and "Referer" not in hd:
                        open(f"ext/esplora/busseto_{y}.jpg", "wb").write(d)
            except Exception as e:
                print(W, y, "ERR", e)
