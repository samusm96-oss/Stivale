#!/usr/bin/env python3
"""Livello "Opere PNRR": progetti del PNRR per comune dai dati aperti di ItaliaDomani.

ItaliaDomani rifiuta i download automatici dai server di GitHub, quindi i due file
si scaricano a mano dal browser (ogni volta che esce una nuova versione, circa ogni 3-4 mesi):
  https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata/PNRR_Progetti.csv
  https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata/PNRR_Localizzazione.csv

Uso:  python3 scripts/pnrr.py ~/Downloads/PNRR_Progetti.csv ~/Downloads/PNRR_Localizzazione.csv

Produce:
  site/data/pnrr.csv          per comune: progetti, fondi PNRR e totali, fondi PNRR per missione
  site/data/pnrr/<regione>.json  i 5 progetti più grandi di ogni comune (caricati solo al clic)
  site/data/meta.json         chiave "pnrr" con la data di estrazione
"""
import json, re, sys, unicodedata
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "data"


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s.split("/")[0])


def euro(s):
    """'1.234.567,89' oppure '1234567.89' -> float"""
    s = s.fillna("").astype(str).str.strip()
    it = s.str.contains(",")
    s = s.where(~it, s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    return pd.to_numeric(s, errors="coerce").fillna(0.0)


def comuni_geo():
    topo = json.loads((OUT / "italia.topo.json").read_text())
    return [g["properties"] for g in topo["objects"]["comuni"]["geometries"]]


def main(f_prog, f_loc):
    P = pd.read_csv(f_prog, sep=";", dtype=str, encoding="utf-8-sig", usecols=[
        "Missione", "CUP", "Codice Locale Progetto", "Stato CUP", "Stato Avanzamento Progetto", "Titolo Progetto",
        "Finanziamento PNRR", "Finanziamento Totale", "Soggetto Attuatore", "Data di Estrazione", "Descrizione Fase Iter di Progetto"])
    L = pd.read_csv(f_loc, sep=";", dtype=str, encoding="utf-8-sig", usecols=[
        "CUP", "Codice Locale Progetto", "Descrizione Regione", "Provincia", "Comune", "Descrizione Comune", "Percentuale di Localizzazione"])
    print("righe progetti", len(P), "righe localizzazioni", len(L))
    print("esempi importi:", P["Finanziamento PNRR"].head(3).tolist(), P["Finanziamento Totale"].head(3).tolist())
    P["pnrr"], P["tot"] = euro(P["Finanziamento PNRR"]), euro(P["Finanziamento Totale"])
    key = ["CUP", "Codice Locale Progetto"]
    P = P.sort_values("pnrr", ascending=False).drop_duplicates(key)
    estr = P["Data di Estrazione"].dropna().iloc[0]

    # localizzazioni comunali con peso normalizzato per progetto
    L = L[L.Comune.fillna("").str.strip().ne("") & L.Provincia.fillna("").str.strip().ne("")].copy()
    L["pct"] = pd.to_numeric(L["Percentuale di Localizzazione"].fillna("").str.replace(",", ".", regex=False), errors="coerce").fillna(0)
    L["n_loc"] = L.groupby(key).CUP.transform("size")
    L["s_pct"] = L.groupby(key).pct.transform("sum")
    L["w"] = (L.pct / L.s_pct).where(L.s_pct > 0, 1 / L.n_loc)

    # codice ISTAT del comune, poi ripiego per nome e regione (fusioni, Sardegna 2026)
    geo = comuni_geo()
    codes = {g["c"] for g in geo}
    byname, byname_r = {}, {}
    for g in geo:
        byname.setdefault(norm(g["n"]), []).append(g)
        byname_r[(norm(g["n"]), norm(g["r"])[:6])] = g
    L["code"] = L.Provincia.str.zfill(3) + L.Comune.str.zfill(3)
    def fix(row):
        if row.code in codes:
            return row.code
        g = byname_r.get((norm(row["Descrizione Comune"]), norm(row["Descrizione Regione"])[:6]))
        if g:
            return g["c"]
        c = byname.get(norm(row["Descrizione Comune"]))
        return c[0]["c"] if c and len(c) == 1 else None
    miss = L.loc[~L.code.isin(codes), ["code", "Descrizione Comune", "Descrizione Regione"]].drop_duplicates()
    remap = {r.code + "|" + str(r["Descrizione Comune"]): fix(r) for _, r in miss.iterrows()}
    L["code"] = [c if c in codes else remap.get(c + "|" + str(n)) for c, n in zip(L.code, L["Descrizione Comune"])]
    lost = L.code.isna().sum()
    print("localizzazioni senza comune riconosciuto:", lost, "su", len(L))
    L = L.dropna(subset=["code"])

    J = L.merge(P, on=key, how="inner")
    print("localizzazioni con progetto:", len(J))
    J["q_pnrr"], J["q_tot"] = J.pnrr * J.w, J.tot * J.w
    J["m"] = J.Missione.str.extract(r"(M\d)", expand=False).fillna("M0")

    agg = J.groupby("code").agg(n=("CUP", "size"), pnrr=("q_pnrr", "sum"), tot=("q_tot", "sum"))
    mis = J.pivot_table(index="code", columns="m", values="q_pnrr", aggfunc="sum", fill_value=0)
    for m in ["M1", "M2", "M3", "M4", "M5", "M6", "M7"]:
        agg[m.lower()] = mis[m] if m in mis else 0
    agg = agg.round(0).astype("int64").reset_index().rename(columns={"code": "c"})
    agg.to_csv(OUT / "pnrr.csv", index=False)
    print("comuni con progetti:", len(agg), "| fondi PNRR localizzati nei comuni (mld):", round(agg.pnrr.sum() / 1e9, 2),
          "| fondi PNRR totali nel file (mld):", round(P.pnrr.sum() / 1e9, 2))

    # progetti principali per comune, un file per regione
    reg = {g["c"]: g["rc"] for g in geo}
    d = OUT / "pnrr"
    d.mkdir(exist_ok=True)
    for f in d.glob("*.json"):
        f.unlink()
    J = J.sort_values("q_pnrr", ascending=False)
    top = {}
    for code, grp in J.groupby("code", sort=False):
        top.setdefault(reg[code], {})[code] = [
            [str(r["Titolo Progetto"])[:120], round(r.q_pnrr), round(r.pnrr), str(r["Stato Avanzamento Progetto"] or ""),
             r.m, str(r["Soggetto Attuatore"] or "")[:70], r.CUP]
            for _, r in grp.head(5).iterrows()]
    for rc, v in top.items():
        (d / f"{rc}.json").write_text(json.dumps(v, ensure_ascii=False, separators=(",", ":")))

    meta_p = OUT / "meta.json"
    meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
    meta["pnrr"] = {"estrazione": pd.to_datetime(estr, dayfirst=True).strftime("%Y-%m-%d"), "comuni": len(agg),
                    "progetti": int(len(P))}
    meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n")
    print("meta:", meta["pnrr"])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
