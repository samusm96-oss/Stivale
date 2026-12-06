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


t = get(B + "/sitemap-0.xml", show=False).decode()
urls = sorted(set(re.findall(r"<loc>([^<]+)</loc>", t)))
print(len(urls), "url")
for u in urls:
    if re.search(r"posti-letto|medic[oi]-di|pediatr|pronto-socc|guardia|struttur|asl|ricovero|attivita-dei-reparti|personale-dipendente", u):
        print("  ", u)
for slug in ["dati-di-struttura-e-di-attivita-dei-reparti-presenti-ciascuna-struttura-di-ricovero",
             "corrispondenze-asl-comuni-e-popolazione-residente-anno-2024", "aziende-sanitarie-locali-asl"]:
    h = get(f"{B}/it/dataset/{slug}/", show=False)
    if not h:
        continue
    h = h.decode("utf-8", "replace")
    fs = sorted(set(re.findall(r'/sites/default/files/opendata/[^"\'\s<>]+\.csv', h)))
    print(slug, fs[:6])
    for f in fs[-1:]:
        get(B + f, n=1200)
