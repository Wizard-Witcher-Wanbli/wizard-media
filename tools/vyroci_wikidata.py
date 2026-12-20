import json, sys, time, urllib.request, urllib.parse
UA = "wizard-media-vyroci/1.0 (GitHub Actions; calendar research)"
import os; os.makedirs("data", exist_ok=True)
YEARS = [2002, 1977, 1952, 1927, 1902, 1877, 1852, 1827, 1802, 1777, 1727, 1627, 1527]
for y in YEARS:
    url = "https://cs.wikipedia.org/w/api.php?" + urllib.parse.urlencode({"action": "parse", "page": str(y), "prop": "wikitext", "format": "json", "formatversion": 2})
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                txt = json.load(r)["parse"]["wikitext"]
            open(f"data/cswiki-{y}.txt", "w").write(txt); print(y, len(txt), file=sys.stderr); break
        except Exception as e:
            print("retry", y, e, file=sys.stderr); time.sleep(5 * (i + 1))
    time.sleep(1)
