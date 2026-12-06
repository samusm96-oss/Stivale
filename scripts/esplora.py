#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura). Lanciata a mano dalla Action "Esplora fonti"."""
import re, urllib.request

UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def get(url, headers=None, n=600, show=True):
    req = urllib.request.Request(url, headers=dict(UA, **(headers or {})))
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            body = r.read()
            print(f"OK {r.status} {len(body)}B {r.headers.get('Content-Type')} {url[:150]}")
            if show:
                print("  ", body[:n].decode("utf-8", "replace").replace("\n", " | ")[:n])
            return body
    except Exception as e:
        print(f"ERR {url[:150]} -> {e}")


print("== ISPRA open-data page assets")
h = get("https://idrogeo.isprambiente.it/app/page/open-data", show=False).decode("utf-8", "replace")
js = re.findall(r'(?:src|href)="([^"]+\.(?:js|css))"', h)
print(js)
for j in js:
    if j.endswith(".js"):
        u = j if j.startswith("http") else "https://idrogeo.isprambiente.it" + (j if j.startswith("/") else "/app/" + j)
        b = get(u, show=False)
        if b:
            t = b.decode("utf-8", "replace")
            for m in sorted(set(re.findall(r'["\'`]([^"\'`]*(?:opendata|open-data|download|\.zip|\.xlsx)[^"\'`]*)["\'`]', t)))[:60]:
                if len(m) < 200:
                    print("   ", m)
print("== ISTAT disoccupazione province (151_914)")
get("https://esploradati.istat.it/SDMXWS/rest/dataflow/IT1/151_914/1.0?references=datastructure", n=300)
get("https://esploradati.istat.it/SDMXWS/rest/data/IT1,151_914,1.0/A.IT+ITH31+023.UNEM_R.N.9.Y15-74.....?startPeriod=2023",
    headers={"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}, n=1500)
get("https://esploradati.istat.it/SDMXWS/rest/data/IT1,151_914,1.0/A..UNEM_R?startPeriod=2024",
    headers={"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}, n=1500)
