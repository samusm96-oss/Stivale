#!/usr/bin/env python3
"""Sanità territoriale per comune (Ministero della Salute, open data, IODL 2.0) -> site/data/sanita.csv

- Medici di medicina generale e pediatri per ASL ("Strutture e attività ASL"): scelte (assistiti) per medico,
  punti di guardia medica ogni 100.000 residenti. Ogni comune prende i valori della sua ASL
  ("Corrispondenze ASL-comuni e popolazione residente").
- Posti letto ospedalieri per 1.000 residenti per provincia ("Posti letto per struttura ospedaliera"),
  sommando i posti delle strutture con sede nella provincia.
Colonne: c, asl, mmg, ped, gm, pl
"""
import csv, io, json, re, sys, unicodedata, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "data"
B = "https://www.dati.salute.gov.it"
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
PAGINE = {"asl": "strutture-e-attivita-asl", "comuni": "corrispondenze-asl-comuni-e-popolazione-residente-anno-{y}",
          "letti": "posti-letto-struttura-ospedaliera-{y}"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
        return r.read()


def trova(slug_tpl):
    """Pagina del dataset più recente (prova gli anni a scendere) e link al CSV."""
    for y in range(2026, 2018, -1):
        slug = slug_tpl.format(y=y)
        try:
            h = get(f"{B}/it/dataset/{slug}/").decode("utf-8", "replace")
        except Exception:
            if "{y}" not in slug_tpl:
                raise
            continue
        fs = sorted(set(re.findall(r'/sites/default/files/[^"\'\s<>]+\.(?:csv|CSV)', h)))
        if fs:
            print(slug, "->", fs[-1])
            return y if "{y}" in slug_tpl else None, fs[-1]
        if "{y}" not in slug_tpl:
            break
    sys.exit(f"dataset non trovato: {slug_tpl}")


def leggi(path):
    b = get(B + path)
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError:
        t = b.decode("latin-1")
    rows = list(csv.reader(io.StringIO(t), delimiter=";"))
    h = [re.sub(r"\s+", " ", x).strip().lower() for x in rows[0]]
    return [dict(zip(h, [x.strip() for x in r])) for r in rows[1:] if len(r) >= len(h) - 1]


def n(v):
    v = (v or "").replace(".", "").replace(",", ".")
    try:
        return float(v)
    except ValueError:
        return None


def col(r, *pref):
    for k in r:
        if any(k.startswith(p) for p in pref):
            return r[k]
    return ""


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s.split("/")[0])


def main():
    _, f_asl = trova(PAGINE["asl"])
    y_com, f_com = trova(PAGINE["comuni"])
    y_let, f_let = trova(PAGINE["letti"])
    asl = leggi(f_asl)
    anno_asl = max(int(r["anno di riferimento"]) for r in asl if r.get("anno di riferimento", "").isdigit())
    A = {}
    for r in asl:
        if r.get("anno di riferimento") != str(anno_asl):
            continue
        k = (r["codice regione"].zfill(3), col(r, "codice azienda").zfill(3))
        med, sc = n(col(r, "totale medici")), n(col(r, "totale scelte per classe di scelte;", "totale scelte per classe di scelte"))
        ped = n(col(r, "totale pediatri"))
        scp = n(col(r, "totale scelte per classe di scelte dei pediatri"))
        res = n(col(r, "totale residenti"))
        gm = n(col(r, "numero medio punti di guardia medica"))
        A[k] = {"nome": col(r, "denominazione asl"), "med": med, "sc": sc, "ped": ped, "scp": scp, "res": res, "gm": gm}
    print("ASL", anno_asl, len(A))

    com = leggi(f_com)
    C = {}
    for r in com:
        k = (r["codice regione"].zfill(3), r["codice azienda"].zfill(3))
        C[r["codice comune"].zfill(6)] = {"asl": k, "pop": n(r["totale"]) or 0, "nome": r["comune"], "reg": r["codice regione"]}
    print("comuni ASL", y_com, len(C), "ASL senza dati di attività:", len({v["asl"] for v in C.values()} - set(A)))

    let = leggi(f_let)
    PL = {}
    for r in let:
        c = col(r, "codice comune").zfill(6)
        PL[c[:3]] = PL.get(c[:3], 0) + (n(col(r, "totale posti letto")) or 0)
    POP = {}
    for c, v in C.items():
        POP[c[:3]] = POP.get(c[:3], 0) + v["pop"]
    print("posti letto", y_let, sum(PL.values()), "province", len(PL))

    topo = json.loads((OUT / "italia.topo.json").read_text())
    gp = {g["properties"]["c"]: g["properties"] for g in topo["objects"]["comuni"]["geometries"]}
    byname = {}
    for c, g in gp.items():
        byname.setdefault((g["rc"], norm(g["n"])), []).append(c)
    out, persi = {}, 0
    for c, v in C.items():
        a = A.get(v["asl"], {})
        cc = c
        if cc not in gp:
            cand = byname.get((str(int(v["reg"]) // 10).zfill(2), norm(v["nome"])), [])
            if len(cand) != 1:
                persi += 1; continue
            cc = cand[0]
        r1 = lambda x, y, k=1: f"{x / y * k:.0f}" if x and y else ""
        pl = PL.get(c[:3], 0) / POP[c[:3]] * 1000 if POP.get(c[:3]) else None
        out[cc] = [cc, a.get("nome", ""), r1(a.get("sc"), a.get("med")), r1(a.get("scp"), a.get("ped")),
                   f"{a['gm'] / a['res'] * 1e5:.1f}" if a.get("gm") and a.get("res") else "", f"{pl:.2f}" if pl else ""]
    print("comuni in mappa:", len(out), "non abbinati:", persi, "senza dato:", len(set(gp) - set(out)))
    if len(out) < 7000:
        sys.exit("troppi pochi comuni, non salvo")
    with open(OUT / "sanita.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["c", "asl", "mmg", "ped", "gm", "pl"])
        w.writerows(sorted(out.values()))
    S = lambda k: sum(a[k] or 0 for a in A.values())
    mp = OUT / "meta.json"
    meta = json.loads(mp.read_text())
    meta["sanita"] = {"anno_asl": anno_asl, "anno_letti": y_let, "anno_comuni": y_com, "asl": len(A),
                      "mmg": round(S("med")), "pediatri": round(S("ped")), "scelte_per_mmg": round(S("sc") / S("med")),
                      "scelte_per_ped": round(S("scp") / S("ped")), "posti_letto": round(sum(PL.values())),
                      "pl_1000": round(sum(PL.values()) / sum(POP.values()) * 1000, 2)}
    mp.write_text(json.dumps(meta, ensure_ascii=False))
    print(meta["sanita"])


if __name__ == "__main__":
    main()
