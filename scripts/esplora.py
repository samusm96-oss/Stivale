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


print("== ISPRA endpoint pir")
t = get("https://idrogeo.isprambiente.it/app/main-UKBC36ST.js", show=False).decode("utf-8", "replace")
t += get("https://idrogeo.isprambiente.it/app/chunk-NHJMASR2.js", show=False).decode("utf-8", "replace")
for m in sorted(set(re.findall(r'["\'`](/?(?:api/)?pir[^"\'`]{0,80}|[^"\'`]{0,60}indicator[^"\'`]{0,60})["\'`]', t)))[:60]:
    print("   ", m)
i = t.find("api:{")
print(t[i:i + 1500])
for u in ["https://idrogeo.isprambiente.it/api/pir/regioni/5", "https://idrogeo.isprambiente.it/api/pir/province/23"]:
    get(u, n=400)
print("== ISTAT DSD 151_914")
x = get("https://esploradati.istat.it/SDMXWS/rest/dataflow/IT1/151_914/1.0?references=datastructure", show=False).decode()
print(re.findall(r'<structure:Dimension id="([^"]+)"[^>]*position="(\d+)"', x))
print(re.findall(r'<structure:Dimension id="([^"]+)"', x))
d = get("https://esploradati.istat.it/SDMXWS/rest/data/IT1,151_914,1.0/A.ITH31+ITC11.......?startPeriod=2024",
        headers={"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}, n=3000)
