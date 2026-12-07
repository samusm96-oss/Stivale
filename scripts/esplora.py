#!/usr/bin/env python3
"""Sonda: scarica le foto aeree che userebbe la scheda del comune (stesso riquadro) per controllarle a vista."""
import math, os, urllib.request
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
os.makedirs("ext/esplora", exist_ok=True)
R = 6378137
merc = lambda a, b, c, d: (R * math.radians(a), R * math.log(math.tan(math.pi / 4 + math.radians(b) / 2)), R * math.radians(c), R * math.log(math.tan(math.pi / 4 + math.radians(d) / 2)))
PCN = "https://wms.pcn.minambiente.it/ogc?map=/ms_ogc/WMS_v1.3/raster/{m}.map&SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&STYLES=&SRS=EPSG:4326&FORMAT=image/jpeg&LAYERS=OI.ORTOIMMAGINI.{y}.32,OI.ORTOIMMAGINI.{y}.33&BBOX={b}&WIDTH={w}&HEIGHT={h}"
for nome, (lon, lat) in {"verona": (10.9916, 45.4384), "zevio": (11.1294, 45.3722), "matera": (16.6043, 40.6664)}.items():
    km, W, H = 2.4, 1000, 625
    dx = km / (111.32 * math.cos(lat * math.pi / 180)) / 2; dy = km * H / W / 110.57 / 2
    b = f"{lon-dx:.6f},{lat-dy:.6f},{lon+dx:.6f},{lat+dy:.6f}"
    urls = {"1988": PCN.format(m="ortofoto_bn_88", y=1988, b=b, w=W, h=H), "2006": PCN.format(m="ortofoto_colore_06", y=2006, b=b, w=W, h=H),
            "oggi": "https://services.arcgisonline.com/arcgis/rest/services/World_Imagery/MapServer/export?bbox=" + ",".join(f"{v:.1f}" for v in merc(lon-dx, lat-dy, lon+dx, lat+dy)) + f"&bboxSR=3857&imageSR=3857&size={W},{H}&format=jpg&f=image"}
    for k, u in urls.items():
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90) as r:
            open(f"ext/esplora/{nome}_{k}.jpg", "wb").write(r.read())
        print(nome, k, os.path.getsize(f"ext/esplora/{nome}_{k}.jpg"))
