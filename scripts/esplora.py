#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura): stampa cosa risponde ciascuna. Lanciata a mano dalla Action "Esplora fonti"."""
import json, sys, time, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def get(url, data=None, headers=None, n=1500):
    h = dict(UA, **(headers or {}))
    req = urllib.request.Request(url, data=data, headers=h)
    t = time.time()
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
            print(f"OK {r.status} {len(body)}B {time.time()-t:.1f}s {url[:140]}")
            print("  ", body[:n].decode("utf-8", "replace").replace("\n", " ")[:n])
            return body
    except Exception as e:
        print(f"ERR {url[:140]} -> {e}")


VT = "https://www.viaggiatreno.it/infomobilita/resteasy/viaggiatreno/"
now = datetime.now(timezone(timedelta(hours=1)))
js = urllib.parse.quote(now.strftime("%a %b %d %Y %H:%M:%S GMT+0100"))
print("== ViaggiaTreno")
get(VT + f"statistiche/{int(time.time()*1000)}")
get(VT + f"partenze/S01700/{js}", n=900)
get(VT + "autocompletaStazione/VERONA", n=300)

print("== EEA download service")
api = "https://eeadmz1-downloads-api-appservice.azurewebsites.net/"
end = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
body = {"countries": ["IT"], "cities": [], "pollutants": ["PM10"], "dataset": 1, "source": "Api",
        "dateTimeStart": (end - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ"), "dateTimeEnd": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "aggregationType": "hour", "email": ""}
b = get(api + "ParquetFile/urls", json.dumps(body).encode(), {"Content-Type": "application/json"}, n=600)
if b:
    lines = b.decode().splitlines()
    print("  url restituiti:", len(lines))
get(api + "Pollutant", n=600)
get("https://discomap.eea.europa.eu/App/AQViewer/download?fqn=Airquality_Dissem.b2g.SamplingPoints&f=csv", n=600)
