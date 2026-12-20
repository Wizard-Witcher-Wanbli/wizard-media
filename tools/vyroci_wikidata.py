import json, sys, time, urllib.request, urllib.parse
UA = "wizard-media-vyroci/1.0 (GitHub Actions; calendar research)"
EP = "https://query.wikidata.org/sparql"
YEARS = [2002, 1977, 1952, 1927, 1902, 1877, 1852, 1827, 1802, 1777, 1727, 1627, 1527]
CZ = "wd:Q213 wd:Q33946 wd:Q42585 wd:Q171150"
def q(sparql):
    url = EP + "?" + urllib.parse.urlencode({"query": sparql, "format": "json"})
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/sparql-results+json"})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)["results"]["bindings"]
        except Exception as e:
            print("retry", e, file=sys.stderr); time.sleep(10 * (i + 1))
    return []
def build(prop, y, cz):
    flt = f"?p wdt:P27 ?c . VALUES ?c {{ {CZ} }} ?cw schema:about ?p ; schema:isPartOf <https://cs.wikipedia.org/> . FILTER(?sl >= 8)" if cz else "FILTER(?sl >= 35)"
    return f"""SELECT DISTINCT ?p ?pLabel ?enLabel ?csd ?end ?d ?sl WHERE {{
 ?p wdt:P31 wd:Q5 ; p:{prop}/psv:{prop} [ wikibase:timeValue ?d ; wikibase:timePrecision 11 ] .
 FILTER(?d >= "{y}-01-01T00:00:00Z"^^xsd:dateTime && ?d < "{y+1}-01-01T00:00:00Z"^^xsd:dateTime)
 ?p wikibase:sitelinks ?sl . {flt}
 OPTIONAL {{ ?p schema:description ?csd FILTER(lang(?csd)="cs") }}
 OPTIONAL {{ ?p schema:description ?end FILTER(lang(?end)="en") }}
 OPTIONAL {{ ?p rdfs:label ?enLabel FILTER(lang(?enLabel)="en") }}
 SERVICE wikibase:label {{ bd:serviceParam wikibase:language "cs,en". }} }}"""
out = []
for y in YEARS:
    for prop, kind in (("P569", "narození"), ("P570", "úmrtí")):
        for cz in (False, True):
            rows = q(build(prop, y, cz)); time.sleep(2)
            for r in rows:
                g = lambda k: r.get(k, {}).get("value", "")
                out.append({"id": g("p").rsplit("/", 1)[-1], "jmeno": g("pLabel"), "en": g("enLabel"), "popis": g("csd") or g("end"),
                            "datum": g("d")[:10], "typ": kind, "rok": y, "vyroci": 2027 - y, "sl": int(g("sl") or 0), "cz": cz})
            print(y, kind, "CZ" if cz else "svet", len(rows), file=sys.stderr)
seen = {}
for o in out:
    k = (o["id"], o["typ"])
    if k not in seen or o["cz"]: seen[k] = {**seen.get(k, {}), **o} if k in seen else o
json.dump(sorted(seen.values(), key=lambda o: o["datum"][5:]), open("data/vyroci-2027-wikidata.json", "w"), ensure_ascii=False, indent=0)
print("total", len(seen), file=sys.stderr)
# run 1
