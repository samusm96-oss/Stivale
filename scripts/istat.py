#!/usr/bin/env python3
"""Livello "Società e popolazione": struttura per età dei comuni (ISTAT, demo.istat.it, POSAS).

Scarica la popolazione residente per età al 1° gennaio dell'anno più recente disponibile
e di dieci anni prima, e produce site/data/popolazione.csv con, per comune:
  pop       residenti
  eta       età media
  vecchiaia indice di vecchiaia (65+ ogni 100 under 15)
  u15, o65  quota di under 15 e di over 65 (%)
  var       variazione dei residenti (%) dall'anno più vecchio disponibile fino a 10 anni prima,
            se il codice comune è lo stesso

Uso: python3 scripts/istat.py            (oppure: python3 scripts/istat.py esplora)
"""
import csv, io, json, re, sys, unicodedata, urllib.request, zipfile
from datetime import date
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
URL = "https://demo.istat.it/data/posas/POSAS_{y}_it_Comuni.zip"
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def scarica(y):
    req = urllib.request.Request(URL.format(y=y), headers=UA)
    with urllib.request.urlopen(req, timeout=180) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    name = next(n for n in z.namelist() if n.lower().endswith(".csv"))
    raw = z.read(name)
    for enc in ("utf-8-sig", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass


def leggi(text):
    """-> {codice: [residenti per età 0..100]}"""
    lines = text.splitlines()
    h = next(i for i, l in enumerate(lines[:10]) if "odice comune" in l)
    sep = ";" if lines[h].count(";") >= lines[h].count(",") else ","
    rd = csv.reader(lines[h:], delimiter=sep)
    head = [c.strip().lower() for c in next(rd)]
    ic = next(i for i, c in enumerate(head) if c.startswith("codice comune"))
    ie = next(i for i, c in enumerate(head) if c.startswith("et"))
    inm = next((i for i, c in enumerate(head) if c == "comune"), None)
    it = next(i for i, c in enumerate(head) if c == "totale")
    out = {}
    for r in rd:
        if len(r) <= max(ic, ie, it):
            continue
        try:
            e = int(r[ie])
        except ValueError:
            continue  # riga del totale (età 999) o note
        if e > 100:
            continue
        code = r[ic].strip().zfill(6)
        out.setdefault(code, [0] * 101)[e] += int(float(r[it] or 0))
        if inm is not None:
            NOMI[code] = r[inm].strip()
    return out


NOMI = {}


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s.split("/")[0])


def ricodifica(rows):
    """Porta i codici ISTAT ai confini in uso (es. nuove province sarde 2026) confrontando i nomi."""
    topo = json.loads((OUT / "italia.topo.json").read_text())
    geo = {g["properties"]["c"]: g["properties"] for g in topo["objects"]["comuni"]["geometries"]}
    byname = {}
    for c, g in geo.items():
        byname.setdefault(norm(g["n"]), []).append(c)
    out, persi = [], 0
    for r in rows:
        c = r[0]
        if c not in geo:
            cand = byname.get(norm(NOMI.get(c, "")), [])
            if len(cand) > 1:  # omonimi: tengo quello nella stessa regione (prime 2 cifre non bastano dopo le riforme)
                cand = [x for x in cand if x not in {o[0] for o in out}]
            if len(cand) != 1:
                persi += 1
                continue
            r = [cand[0]] + r[1:]
        out.append(r)
    print("comuni ricodificati per nome; non trovati:", persi)
    return sorted(out)


def esplora():
    for y in range(date.today().year + 1, date.today().year - 2, -1):
        try:
            t = scarica(y)
            print(y, "ok"); print("\n".join(t.splitlines()[:5])); return
        except Exception as e:
            print(y, e)


def main():
    anno, cur = None, None
    for y in range(date.today().year + 1, date.today().year - 3, -1):
        try:
            cur, anno = leggi(scarica(y)), y
            break
        except Exception as e:
            print(f"{y}: {e}")
    if not cur or len(cur) < 7000:
        sys.exit("dati ISTAT non disponibili")
    old, anno_old = {}, None
    for y in range(anno - 10, anno - 4):  # l'archivio POSAS online parte da qualche anno fa: prendo il più vecchio
        try:
            old, anno_old = leggi(scarica(y)), y
            break
        except Exception as e:
            print(f"{y}: {e}")
    rows = []
    for c, v in sorted(cur.items()):
        p = sum(v)
        if not p:
            continue
        u15, o65 = sum(v[:15]), sum(v[65:])
        eta = sum((i + .5) * n for i, n in enumerate(v)) / p
        po = sum(old.get(c, [])) if c in old else None
        rows.append([c, p, f"{eta:.1f}", f"{o65 / u15 * 100:.0f}" if u15 else "", f"{u15 / p * 100:.1f}", f"{o65 / p * 100:.1f}",
                     f"{(p / po - 1) * 100:.1f}" if po else ""])
    rows = ricodifica(rows)
    with open(OUT / "popolazione.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["c", "pop", "eta", "vecchiaia", "u15", "o65", "var"]); w.writerows(rows)
    meta_p = OUT / "meta.json"
    meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
    tot = sum(r[1] for r in rows)
    meta["popolazione"] = {"al": f"{anno}-01-01", "confronto": f"{anno_old}-01-01" if old else None, "comuni": len(rows), "residenti": tot}
    meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n")
    print("popolazione:", meta["popolazione"])


if __name__ == "__main__":
    esplora() if sys.argv[1:] == ["esplora"] else main()
