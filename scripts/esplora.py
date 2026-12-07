#!/usr/bin/env python3
"""Sonda: richiesta all'ortofoto come la farebbe un browser, e catena del certificato del server."""
import subprocess, urllib.request
u = ("https://wms.pcn.minambiente.it/ogc?map=/ms_ogc/WMS_v1.3/raster/ortofoto_bn_88.map&SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&STYLES=&SRS=EPSG:4326"
     "&FORMAT=image/jpeg&LAYERS=OI.ORTOIMMAGINI.1988.32,OI.ORTOIMMAGINI.1988.33&BBOX=10.028365,44.969216,10.058835,44.987984&WIDTH=1600&HEIGHT=1000")
H = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
     "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8", "Accept-Language": "it-IT,it;q=0.9",
     "Referer": "https://samusm96-oss.github.io/", "Sec-Fetch-Dest": "image", "Sec-Fetch-Mode": "no-cors", "Sec-Fetch-Site": "cross-site"}
try:
    with urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=90) as r:
        d = r.read(); print("browser-like:", r.status, r.headers.get("Content-Type"), len(d)); print(dict(r.headers))
except Exception as e:
    print("ERR", e)
print(subprocess.run("echo | openssl s_client -connect wms.pcn.minambiente.it:443 -servername wms.pcn.minambiente.it -showcerts 2>&1 | grep -E 's:|i:|Verify|Protocol|Cipher'", shell=True, capture_output=True, text=True).stdout)
print(subprocess.run(f"curl -sS -o /dev/null -w '%{{http_code}} %{{content_type}} %{{size_download}} %{{time_total}}s http%{{http_version}}\\n' '{u}'", shell=True, capture_output=True, text=True))
