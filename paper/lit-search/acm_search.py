import json, urllib.request, urllib.parse, sys
Q = {
 "g1": ["offline data synchronization conflicts health", "intermittent connectivity clinic", "offline first mobile health sync",
        "duplicate records offline data collection", "data loss synchronization mobile health developing regions"],
 "g2": ["idempotency key", "idempotent retries mobile client", "offline outbox web application", "service worker offline synchronization",
        "exactly once mobile app requests"],
 "g3": ["sync conflict user interface", "showing conflicts to users offline", "local-first invariants", "conflict resolution operational dashboard"],
}
out = {}
for g, qs in Q.items():
    for q in qs:
        url = "https://api.crossref.org/works?" + urllib.parse.urlencode({"query.bibliographic": q, "filter": "prefix:10.1145", "rows": 20, "select": "DOI,title,container-title,issued"})
        req = urllib.request.Request(url, headers={"User-Agent": "paper-lit-check/1.0"})
        items = json.load(urllib.request.urlopen(req, timeout=60))["message"]["items"]
        out[f"{g}|{q}"] = [{"doi": i["DOI"], "title": (i.get("title") or [""])[0], "venue": (i.get("container-title") or [""])[0], "year": i.get("issued", {}).get("date-parts", [[None]])[0][0]} for i in items]
json.dump(out, open("crossref.json", "w"), indent=1)
for k, v in out.items():
    print("##", k)
    for i in v: print(f"  {i['year']} | {i['title'][:110]} | {i['venue'][:40]}")
