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


print("== Farmacie")
t = get("https://www.dati.salute.gov.it/dati/dettaglioDataset.jsp?menu=dati&idPag=5", show=False).decode("utf-8", "replace")
links = sorted(set(re.findall(r'(?:https?://[^"\'\s<>]+|/[^"\'\s<>]*)\.(?:csv|CSV|json|xml|zip)', t)))
print(links[:30])
i = t.lower().find("farmacie"); print(t[i - 300:i + 600] if i > 0 else "nessun testo farmacie")
for l in links:
    if "5" in l and ("csv" in l.lower()):
        u = l if l.startswith("http") else "https://www.dati.salute.gov.it" + l
        get(u, n=800)
