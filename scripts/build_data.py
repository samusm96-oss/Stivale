"""Rigenera site/data a partire dai repository sorgente.

Prerequisiti (cartella ext/ accanto a questo progetto):
  git clone --depth 1 https://github.com/openpolis/geojson-italy ext/op
  git clone --depth 1 https://github.com/PalermoHub/potere_d-acquisto_reale ext/pa
  git clone --depth 1 https://github.com/LucaDDDD/benzina-data ext/benzina
  git clone --depth 1 https://github.com/ondata/rete_ricarica_veicoli_elettrici ext/rr
  curl -o ext/ppm.csv https://raw.githubusercontent.com/PyPSA/powerplantmatching/master/powerplants.csv
  pip install pandas pmtiles mapbox-vector-tile ; npm i -g mapshaper
I terremoti si scaricano da:
  https://webservices.ingv.it/fdsnws/event/1/query?starttime=...&minmag=2&minlat=35&maxlat=48&minlon=6&maxlon=19.5&format=text
e si salvano in ext/ingv.txt (formato text FDSN).
"""
import csv, glob, gzip, json, re, subprocess, sys, unicodedata
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
EXT, OUT = ROOT / "ext", ROOT / "site" / "data"
OUT.mkdir(parents=True, exist_ok=True)


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s.split("/")[0])


def confini():
    src = EXT / "op/geojson/limits_IT_municipalities.geojson"
    subprocess.run(["mapshaper", str(src),
        "-filter-fields", "com_istat_code,name,prov_acr,prov_istat_code,reg_name,reg_istat_code",
        "-rename-fields", "c=com_istat_code,n=name,p=prov_acr,pc=prov_istat_code,r=reg_name,rc=reg_istat_code",
        "-simplify", "11%", "weighted", "keep-shapes", "-clean", "-rename-layers", "comuni",
        "-dissolve", "pc", "copy-fields=p,r", "+", "name=prov",
        "-dissolve", "rc", "target=comuni", "copy-fields=r", "+", "name=reg",
        "-o", str(OUT / "italia.topo.json"), "format=topojson", "quantization=80000", "target=comuni,prov,reg"], check=True)


def reddito():
    """Legge i valori comunali dalle tile vettoriali del progetto PalermoHub e li unisce ai codici ISTAT 2026."""
    from pmtiles.reader import Reader, MmapSource, all_tiles
    import mapbox_vector_tile as mvt
    f = open(EXT / "pa/dist/geo/potere_acquisto_comuni.pmtiles", "rb")
    red = {}
    for (z, x, y), data in all_tiles(Reader(MmapSource(f)).get_bytes):
        if z != 9:
            continue
        for lay in mvt.decode(gzip.decompress(data)).values():
            for ft in lay["features"]:
                red[ft["properties"]["pro_com"]] = ft["properties"]
    # controllo incrociato con le classifiche pubblicate (n_contribuenti a volte corrotto nelle tile)
    rk = {e["pro_com"]: e for e in json.load(open(EXT / "pa/dist/geo/rankings.json"))["redditi_comuni"]}
    for k, p in red.items():
        if not isinstance(p.get("n_contribuenti"), (int, float)) and k in rk:
            p["n_contribuenti"] = rk[k]["n_contribuenti"]
    geo = json.load(open(EXT / "op/geojson/limits_IT_municipalities.geojson"))
    byname, rbyname = {}, {}
    for p in red.values():
        byname.setdefault((norm(p["comune"]), norm(p["regione"][:8])), []).append(p)
        rbyname.setdefault(norm(p["comune"]), []).append(p)
    rows = []
    for ft in geo["features"]:
        g = ft["properties"]; code = g["com_istat_code"]; p = red.get(code)
        same = p and (norm(p["comune"]) == norm(g["name"]) or (g["reg_name"] != "Sardegna" and norm(p["regione"][:6]) == norm(g["reg_name"][:6])))
        if not same:
            c = byname.get((norm(g["name"]), norm(g["reg_name"][:8]))) or rbyname.get(norm(g["name"]))
            p = c[0] if c and len(c) == 1 else None
        if p and isinstance(p.get("n_contribuenti"), (int, float)):
            rows.append([code, round(p["reddito_medio_euro"]), int(p["n_contribuenti"]), p.get("popolazione") or ""])
    with open(OUT / "reddito.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["c", "reddito", "contribuenti", "popolazione"]); w.writerows(sorted(rows))


def carburanti():
    last = sorted(glob.glob(str(EXT / "benzina/data/*/*/prezzo_alle_8-*.csv.gz")))[-1]
    day = last[-15:-7]
    an = pd.read_csv(last.replace("prezzo_alle_8", "anagrafica_impianti_attivi"), sep="|", skiprows=1, dtype=str, engine="python", quoting=3, on_bad_lines="skip")
    pr = pd.read_csv(last, sep="|", skiprows=1, dtype={"idImpianto": str}, engine="python", quoting=3)
    pr["d"] = pd.to_datetime(pr.dtComu, format="%d/%m/%Y %H:%M:%S", errors="coerce")
    pr = pr[pr.d >= pd.Timestamp(day) - pd.Timedelta(days=30)]
    def pick(fuel, self_=None):
        s = pr[pr.descCarburante == fuel]
        if self_ is not None:
            s = s[s.isSelf == self_]
        return s[(s.prezzo > .5) & (s.prezzo < 3.5)].groupby("idImpianto").prezzo.min()
    an["lat"] = pd.to_numeric(an.Latitudine, errors="coerce"); an["lon"] = pd.to_numeric(an.Longitudine, errors="coerce")
    an = an[an.lat.between(35.2, 47.2) & an.lon.between(6.5, 18.7)]
    for k, s in {"b": pick("Benzina", 1), "g": pick("Gasolio", 1), "gpl": pick("GPL"), "met": pick("Metano")}.items():
        an[k] = an.idImpianto.map(s)
    an = an[an[["b", "g", "gpl", "met"]].notna().any(axis=1)]
    out = pd.DataFrame({"lat": an.lat.round(4), "lon": an.lon.round(4), "brand": an.Bandiera.fillna("").str.replace("Pompe Bianche", "Pompa bianca"),
                        "tipo": an["Tipo Impianto"].str[0], "comune": an.Comune.str.title(), "prov": an.Provincia,
                        "b": an.b, "g": an.g, "gpl": an.gpl, "met": an.met})
    out.to_csv(OUT / "carburanti.csv", index=False, float_format="%.4g")


def terremoti():
    rows = []
    for line in open(EXT / "ingv.txt"):
        if line.startswith("#"):
            continue
        c = line.rstrip("\n").split("|")
        rows.append([c[1][:16] + "Z", round(float(c[2]), 3), round(float(c[3]), 3), round(float(c[4]), 1), c[10], c[9], c[12]])
    with open(OUT / "terremoti.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["t", "lat", "lon", "depth", "mag", "mt", "luogo"]); w.writerows(rows)


def centrali():
    p = pd.read_csv(EXT / "ppm.csv"); p = p[p.Country == "Italy"]
    p = p[p.DateOut.isna() | (p.DateOut > pd.Timestamp.now().year)]
    p = p[~p.Fueltype.isin(["Heat Storage", "Hydrogen Storage"])]
    m = {"Natural Gas": "gas", "Hydro": "idro", "Hard Coal": "carbone", "Lignite": "carbone", "Wind": "eolico", "Solar": "solare", "Oil": "petrolio",
         "Battery": "batterie", "Nuclear": "nucleare", "Geothermal": "geotermico", "Waste": "bio", "Solid Biomass": "bio", "Biogas": "bio"}
    o = pd.DataFrame({"nome": p.Name, "fonte": p.Fueltype.map(m).fillna("altro"), "tecnologia": p.Technology, "mw": p.Capacity.round(1),
                      "anno": p.DateIn.astype("Int64"), "lat": p.lat.round(4), "lon": p.lon.round(4)}).dropna(subset=["lat", "lon"])
    o.to_csv(OUT / "centrali.csv", index=False)


def colonnine():
    c = pd.read_csv(EXT / "rr/data/pdr_latest_ready.csv", low_memory=False)
    c["kw"] = pd.to_numeric(c.potenza_erogabile, errors="coerce") / 1000
    g = c.groupby("id_location").agg(lat=("latitudine_evse", "first"), lon=("longitudine_evse", "first"), n=("id_evse", "size"),
                                     kw=("kw", "max"), nome=("nome_location", "first"), comune=("comune", "first"), prov=("provincia", "first"))
    g = g[g.lat.between(35, 47.2) & g.lon.between(6.5, 18.7)]
    g["kw"] = g.kw.round(0).astype("Int64"); g["nome"] = g.nome.astype(str).str.slice(0, 60)
    g[["lat", "lon", "n", "kw", "nome", "comune", "prov"]].round({"lat": 5, "lon": 5}).to_csv(OUT / "colonnine.csv", index=False)


if __name__ == "__main__":
    steps = sys.argv[1:] or ["confini", "reddito", "carburanti", "terremoti", "centrali", "colonnine"]
    for s in steps:
        print("→", s); globals()[s]()
