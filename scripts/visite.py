"""Visite settimanali del sito da GoatCounter.

Legge le statistiche degli ultimi 7 giorni completi dall'API di GoatCounter
(https://www.goatcounter.com/help/api) e aggiorna:
  docs/visite.csv   una riga per settimana: visite, clic sull'email, provenienze principali
  docs/visite.json  dettaglio dell'ultima settimana: pagine, eventi, provenienze

Serve il segreto GOATCOUNTER_TOKEN (chiave API con il permesso "Read statistics").
Senza token il programma lo dice ed esce senza errore, così il workflow non fallisce.
"""
import csv, datetime as dt, json, os, sys, urllib.error, urllib.parse, urllib.request

SITO = os.environ.get("GOATCOUNTER_SITE", "stivaleit")
TOKEN = os.environ.get("GOATCOUNTER_TOKEN", "").strip()
BASE = f"https://{SITO}.goatcounter.com/api/v0"
CSV, JSON = "docs/visite.csv", "docs/visite.json"


def api(path, **q):
    url = f"{BASE}/{path}?{urllib.parse.urlencode(q)}"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        corpo = e.read().decode("utf-8", "replace")[:500]
        print(f"GoatCounter ha risposto {e.code} a {BASE}/{path}: {corpo}")
        raise


def main():
    if not TOKEN:
        print("Manca il segreto GOATCOUNTER_TOKEN: nessuna statistica letta.")
        return 0
    oggi = dt.date.today()
    fine = oggi - dt.timedelta(days=1)
    inizio = oggi - dt.timedelta(days=7)
    periodo = {"start": f"{inizio}T00:00:00Z", "end": f"{fine}T23:59:59Z"}

    tot = api("stats/total", **periodo)
    hits = api("stats/hits", limit=50, **periodo).get("hits", [])
    refs = api("stats/toprefs", limit=15, **periodo).get("stats", [])

    pagine = [{"path": h.get("path"), "visite": h.get("count", 0)} for h in hits if not h.get("event")]
    eventi = [{"evento": h.get("path"), "clic": h.get("count", 0)} for h in hits if h.get("event")]
    provenienze = [{"da": r.get("name") or "(diretto)", "visite": r.get("count", 0)} for r in refs]
    visite = tot.get("total", 0)
    clic_email = sum(e["clic"] for e in eventi if str(e["evento"]).startswith("contatto-email"))

    os.makedirs("docs", exist_ok=True)
    with open(JSON, "w", encoding="utf-8") as f:
        json.dump({"dal": str(inizio), "al": str(fine), "visite": visite, "eventi_totali": tot.get("total_events", 0),
                   "clic_email": clic_email, "pagine": pagine, "eventi": eventi, "provenienze": provenienze},
                  f, ensure_ascii=False, indent=1)

    righe = []
    if os.path.exists(CSV):
        with open(CSV, encoding="utf-8") as f:
            righe = [r for r in csv.DictReader(f) if r["dal"] != str(inizio)]
    righe.append({"dal": str(inizio), "al": str(fine), "visite": visite, "clic_email": clic_email,
                  "lavora_con_me": sum(p["visite"] for p in pagine if "lavora" in str(p["path"])),
                  "provenienze": "; ".join(f'{p["da"]} {p["visite"]}' for p in provenienze[:5])})
    with open(CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[-1]))
        w.writeheader()
        w.writerows(righe)
    print(f"Settimana {inizio} - {fine}: {visite} visite, {clic_email} clic sull'email")
    return 0


if __name__ == "__main__":
    sys.exit(main())
