#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura). Lanciata a mano dalla Action "Esplora fonti"."""
import json, urllib.request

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


print("== ISPRA comune completo")
print(json.dumps(json.loads(get("https://idrogeo.isprambiente.it/api/pir/comuni/023091", show=False))))
print("== Elenco comuni ISTAT")
b = get("https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.csv", show=False)
if b:
    t = b.decode("latin-1").splitlines()
    print(t[0]); print(t[1]); print([l for l in t if "Sassari" in l][:2])
print("== Lavoro: aree e occupazione")
get("https://esploradati.istat.it/SDMXWS/rest/data/IT1,151_914,1.0/A..UNEM_R.9.Y15-74.99.TOTAL.TOTAL?startPeriod=2025",
    headers={"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}, n=200)
x = get("https://esploradati.istat.it/SDMXWS/rest/data/IT1,151_914,1.0/A..UNEM_R.9.Y15-74.99.TOTAL.TOTAL?startPeriod=2025",
        headers={"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}, show=False)
if x:
    print(sorted(set(l.split(",")[2] for l in x.decode().splitlines()[1:])))
get("https://esploradati.istat.it/SDMXWS/rest/data/IT1,150_915,1.0/A.ITH31.......?startPeriod=2025",
    headers={"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}, n=1200)
print("== Farmacie")
for u in ["https://www.dati.salute.gov.it/imgs/C_17_dataset_5_download_itemDownload0_upFile.CSV",
          "https://www.dati.salute.gov.it/dati/dettaglioDataset.jsp?menu=dati&idPag=5"]:
    get(u, n=900)
