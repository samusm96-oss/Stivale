#!/usr/bin/env python3
"""Sonde: ortofoto storiche del Geoportale nazionale (WMS) e immagini recenti, per la scheda del comune."""
import re, urllib.request
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
B = (10.97, 45.43, 11.01, 45.45)  # Verona centro


def get(u, show=True):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90) as r:
            b = r.read(); print("OK", r.status, len(b), r.headers.get("Content-Type"), {k: v for k, v in r.headers.items() if k.lower().startswith("access-control")}, u[:150]); return b
    except Exception as e:
        print("ERR", u[:150], e)


for m in ["ortofoto_bn_88", "ortofoto_bn_94", "ortofoto_colore_00", "ortofoto_colore_06", "ortofoto_colore_12"]:
    for sch in ["https", "http"]:
        b = get(f"{sch}://wms.pcn.minambiente.it/ogc?map=/ms_ogc/WMS_v1.3/raster/{m}.map&service=wms&request=getCapabilities&version=1.3.0", False)
        if b:
            t = b.decode("utf-8", "replace")
            print("   layer:", re.findall(r"<Name>([^<]+)</Name>", t)[:12])
            lay = ",".join(x for x in re.findall(r"<Name>([^<]+)</Name>", t) if "ORTO" in x.upper())
            g = get(f"{sch}://wms.pcn.minambiente.it/ogc?map=/ms_ogc/WMS_v1.3/raster/{m}.map&SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS={lay}&STYLES=&SRS=EPSG:4326&BBOX={B[0]},{B[1]},{B[2]},{B[3]}&WIDTH=800&HEIGHT=500&FORMAT=image/jpeg", False)
            break
get(f"https://services.arcgisonline.com/arcgis/rest/services/World_Imagery/MapServer/export?bbox={B[0]},{B[1]},{B[2]},{B[3]}&bboxSR=4326&imageSR=3857&size=800,500&format=jpg&f=image", False)
get("https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer?f=json", False)
