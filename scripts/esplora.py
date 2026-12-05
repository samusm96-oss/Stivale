#!/usr/bin/env python3
"""Sonde sulle fonti candidate (solo lettura). Lanciata a mano dalla Action "Esplora fonti"."""
import io, json, time, urllib.request
from datetime import datetime, timezone, timedelta

UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}


def get(url, data=None, headers=None, n=800, quiet=False):
    req = urllib.request.Request(url, data=data, headers=dict(UA, **(headers or {})))
    t = time.time()
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            body = r.read()
            print(f"OK {r.status} {len(body)}B {time.time()-t:.1f}s {url[:150]}")
            if not quiet:
                print("  ", body[:n].decode("utf-8", "replace").replace("\n", " | ")[:n])
            return body
    except Exception as e:
        print(f"ERR {url[:150]} -> {e}")


api = "https://eeadmz1-downloads-api-appservice.azurewebsites.net/"
sw = get(api + "swagger/v1/swagger.json", quiet=True)
if sw:
    j = json.loads(sw)
    for p, v in j.get("paths", {}).items():
        print("  path", p, list(v))
end = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
body = {"countries": ["IT"], "cities": [], "pollutants": ["PM10"], "dataset": 1, "source": "Api",
        "dateTimeStart": (end - timedelta(hours=30)).strftime("%Y-%m-%dT%H:%M:%SZ"), "dateTimeEnd": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "aggregationType": "hour", "email": ""}
urls = get(api + "ParquetFile/urls", json.dumps(body).encode(), {"Content-Type": "application/json"}, quiet=True).decode().split()[1:]
import pyarrow.parquet as pq
for u in urls[:2]:
    b = get(u, quiet=True)
    t = pq.read_table(io.BytesIO(b)).to_pandas()
    print(t.dtypes); print(t.tail(4).to_string()); print("righe", len(t), "min", t.iloc[:, 3].min() if len(t.columns) > 3 else "")
for m in ["https://discomap.eea.europa.eu/App/AQViewer/download?fqn=Airquality_Dissem.b2g.SamplingPoints&f=csv",
          "https://discomap.eea.europa.eu/map/fme/metadata/PanEuropean_metadata.csv"]:
    get(m, n=700)
