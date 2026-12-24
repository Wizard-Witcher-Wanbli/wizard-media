import json, time, urllib.request, urllib.parse, os
UA = "wizard-media-search/1.0 (GitHub Actions)"
Q = [l.strip() for l in open("tools/commons_queries.txt", encoding="utf-8") if l.strip()]
def get(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception as e:
            time.sleep(20 * (i + 1))
    return {}
os.makedirs("data", exist_ok=True)
out = open("data/commons-search.txt", "w", encoding="utf-8")
for q in Q:
    out.write(f"### {q}\n")
    d = get({"action": "query", "format": "json", "generator": "search", "gsrsearch": q, "gsrnamespace": 6,
             "gsrlimit": 12, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1600})
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {})
        g = lambda k: (m.get(k, {}).get("value") or "").replace("\n", " ")[:120]
        out.write(f"{p['title']} | {ii.get('width')}x{ii.get('height')} | {g('LicenseShortName')} | {g('Artist')} | {g('DateTimeOriginal')} | {ii.get('url')}\n")
    out.flush(); time.sleep(8)
