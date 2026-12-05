#!/usr/bin/env python3
"""Livello "Opere PNRR": progetti del PNRR per comune dai dati aperti di ItaliaDomani.

Uso:  python3 scripts/pnrr.py esplora   -> stampa intestazioni e righe di esempio
      python3 scripts/pnrr.py           -> costruisce site/data/pnrr.csv e pnrr_top.json
"""
import io, sys, urllib.request

BASE = "https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata/"
FILES = {"progetti": BASE + "PNRR_Progetti.csv", "loc": BASE + "PNRR_Localizzazione.csv"}
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def stream_lines(url, max_lines=None):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as r:
        enc = None
        for i, raw in enumerate(r):
            if enc is None:
                enc = "utf-8-sig"
                try:
                    raw.decode(enc)
                except UnicodeDecodeError:
                    enc = "latin-1"
            yield raw.decode(enc, errors="replace").rstrip("\r\n")
            if max_lines and i + 1 >= max_lines:
                return


def esplora():
    for k, u in FILES.items():
        print(f"=== {k} {u}")
        for line in stream_lines(u, 4):
            print(line[:1500])


if __name__ == "__main__":
    esplora() if sys.argv[1:] == ["esplora"] else print("costruzione non ancora scritta")
