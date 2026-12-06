#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura). Lanciata a mano dalla Action "Esplora fonti"."""
import re, time, urllib.request

UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def get(url, headers=None, n=600, show=True):
    req = urllib.request.Request(url, headers=dict(UA, **(headers or {})))
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            body = r.read()
            print(f"OK {r.status} {len(body)}B {r.headers.get('Content-Type')} {url[:150]}")
            if show:
                print("  ", body[:n].decode("utf-8", "replace").replace("\n", " | ")[:n])
            return body
    except Exception as e:
        print(f"ERR {url[:150]} -> {e}")


print("== ISTAT dataflow lavoro")
b = get("https://esploradati.istat.it/SDMXWS/rest/dataflow/IT1", show=False)
if b:
    t = b.decode("utf-8", "replace")
    for m in re.finditer(r'<structure:Dataflow id="([^"]+)"[^>]*>.*?<common:Name xml:lang="it">([^<]+)</common:Name>', t, re.S):
        if re.search(r"disoccup|occupazione|forze di lavoro", m.group(2), re.I):
            print("  ", m.group(1), "|", m.group(2)[:110])
print("== ISPRA IdroGEO")
h = get("https://idrogeo.isprambiente.it/app/page/open-data", show=False)
if h:
    print(sorted(set(re.findall(r'https?://[^"\' <>]+\.(?:zip|xlsx|csv|json)', h.decode("utf-8", "replace"))))[:40])
for u in ["https://idrogeo.isprambiente.it/api/pir/comuni/023091", "https://idrogeo.isprambiente.it/api/pir/comuni?codice=023091",
          "https://idrogeo.isprambiente.it/opendata/", "https://idrogeo.isprambiente.it/api/opendata"]:
    get(u)
