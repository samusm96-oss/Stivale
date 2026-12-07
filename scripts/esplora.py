#!/usr/bin/env python3
"""Sonda: foto dei luoghi nel comune secondo Wikidata (stessa query della scheda del comune)."""
import json, urllib.parse, urllib.request
UA = {"User-Agent": "stivale-open-data/1.0 (+https://github.com/samusm96-oss/Stivale)"}
for c in ["023091", "023097", "017029", "036023"]:
    q = f"""SELECT ?item ?img ?cat WHERE {{ ?item wdt:P635 "{c}". OPTIONAL{{?item wdt:P18 ?img}} OPTIONAL{{?item wdt:P373 ?cat}} }}"""
    r = json.loads(urllib.request.urlopen(urllib.request.Request("https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(q), headers=UA), timeout=60).read())
    b = r["results"]["bindings"]; it = b[0]["item"]["value"].split("/")[-1]
    print(c, it, [x.get("img", {}).get("value", "").split("/")[-1] for x in b], b[0].get("cat", {}).get("value"))
    q2 = f"""SELECT ?x ?xLabel ?img ?sl WHERE {{ ?x wdt:P131 wd:{it}; wdt:P18 ?img; wikibase:sitelinks ?sl.
      FILTER NOT EXISTS {{ ?x wdt:P31 ?t. VALUES ?t {{ wd:Q34442 wd:Q46622 wd:Q83620 wd:Q79007 wd:Q2143825 wd:Q1248784 wd:Q55488 wd:Q728937 }} }}
      SERVICE wikibase:label{{bd:serviceParam wikibase:language "it,en"}} }} ORDER BY DESC(?sl) LIMIT 12"""
    r = json.loads(urllib.request.urlopen(urllib.request.Request("https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(q2), headers=UA), timeout=60).read())
    for x in r["results"]["bindings"]:
        print("   ", x["xLabel"]["value"], "|", urllib.parse.unquote(x["img"]["value"].split("/")[-1])[:70])
