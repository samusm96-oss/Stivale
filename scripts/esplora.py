#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura)."""
import re, urllib.request

UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
B = "https://www.dati.salute.gov.it"


def get(url, show=True, n=700):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
            b = r.read()
            print(f"OK {len(b)}B {url[:150]}")
            if show:
                print("  ", b[:n].decode("utf-8", "replace").replace("\n", " | "))
            return b
    except Exception as e:
        print(f"ERR {url[:150]} -> {e}")


for slug in ["strutture-e-attivita-asl", "corrispondenze-asl-comuni-e-popolazione-residente-anno-2024",
             "posti-letto-stabilimento-ospedaliero-e-disciplina-2023", "posti-letto-struttura-ospedaliera-2023"]:
    h = get(f"{B}/it/dataset/{slug}/", show=False)
    if not h:
        continue
    h = h.decode("utf-8", "replace")
    fs = sorted(set(re.findall(r'/sites/default/files/[^"\'\s<>]+\.(?:csv|CSV)', h)))
    print(slug, fs[:8])
    for f in fs[-1:]:
        b = get(B + f, show=False)
        if b:
            L = b.decode("utf-8", "replace").splitlines()
            print("   righe", len(L)); print("   " + "\n   ".join(L[:4]))
