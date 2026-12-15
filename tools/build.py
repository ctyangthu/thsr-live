"""Inline timetable + map data into src/app.html and write the site into dist/.

    python3 tools/build.py

dist/index.html     standalone page (GitHub Pages, or open directly in a browser)
dist/artifact.html  page body only, for hosts that add their own document skeleton
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / "src" / "app.html").read_text(encoding="utf-8")
tt = json.loads((ROOT / "data" / "timetable-2026-02-02.json").read_text(encoding="utf-8"))
geo = json.loads((ROOT / "data" / "map.json").read_text(encoding="utf-8"))
# official arrival times per stop (tools/fetch_arrivals.py + tools/build_arrivals.py), as "a" beside "t"
arrivals = json.loads((ROOT / "data" / "arrivals.json").read_text(encoding="utf-8"))
fetched = set(arrivals.get("dates", []))
def with_arr(t, table):  # "a": usual arrivals, "ab": {weekday or date: arrivals} where they differ
    x = table.get(t["no"])
    if "dates" in t and not fetched & set(t["dates"]):
        return t   # a dated train never searched (e.g. a past date): its arrivals stay estimates
    return {**t, "a": x["base"], **({"ab": x["by"]} if "by" in x else {})} if x else t
tt = [with_arr(t, arrivals.get("regular", {})) for t in tt]

# special timetables (data/specials.json). A 疏運 period's timetable replaces the weekly one on its
# dates; a "mode": "add" entry (e.g. 週末增班) puts extra trains on top of the weekly timetable on
# the dates each train lists. Extra trains announced separately come in "extras" (tagged, with a
# note shown in the detail panel).
import datetime
link = lambda url, label: f'（<a href="{url}" target="_blank" rel="noopener">{label}</a>）'
specials = []
for p in json.loads((ROOT / "data" / "specials.json").read_text(encoding="utf-8")):
    base = json.loads((ROOT / "data" / p["timetable"]).read_text(encoding="utf-8"))
    arr = arrivals.get(p["id"], {})
    add = p.get("mode") == "add"
    trains = list(base["trains"])
    if add:
        tn = p.get("trainNotes", {})
        trains = [{**t, "tag": p["tag"], "note": p["note"] + ("；" + tn[t["no"]] if t["no"] in tn else "") + link(p["url"], "高鐵公告")} for t in trains]
    for ex in p.get("extras", []):
        for t in json.loads((ROOT / "data" / ex["file"]).read_text(encoding="utf-8"))["trains"]:
            if ex.get("replaces"):   # takes the place of the same-numbered train on its dates
                trains = [b if b["no"] != t["no"] else {**b, "dates": [d for d in b["dates"] if d not in t["dates"]]} for b in trains]
                trains = [b for b in trains if b["dates"]]
            note = ex["note"] + ("；" + ex["addedStopsNote"] if t["no"] in ex.get("addedStops", []) else "")
            trains.append({**t, "tag": ex["tag"], "note": note + link(ex["url"], ex.get("linkLabel", "高鐵公告"))})
    trains = [with_arr(t, arr) for t in trains]   # after the replacements above have settled each train's dates
    dates = sorted({d for t in trains for d in t["dates"]})
    for d in dates:
        nos = [t["no"] for t in trains if d in t["dates"]]
        if add:   # an added train must not share a number with a weekly train running that day
            wd = datetime.date.fromisoformat(d).weekday()
            nos += [t["no"] for t in tt if t["days"][wd]]
        assert len(nos) == len(set(nos)), f"duplicate train numbers on {d}"
    entry = {"id": p["id"], "name": p["name"], "from": base["from"], "to": base["to"], "links": p["links"], "trains": trains}
    specials.append({**entry, "mode": "add", "dates": dates} if add else entry)
# an added train's date must not fall in a 疏運 period (that period's own timetable applies there)
for a in (x for x in specials if x.get("mode") == "add"):
    for r in (x for x in specials if x.get("mode") != "add"):
        clash = [d for d in a["dates"] if r["from"] <= d <= r["to"]]
        assert not clash, f'{a["name"]} dates inside {r["name"]}: {clash}'

compact = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
body = (src.replace("__TIMETABLE_JSON__", compact(tt)).replace("__MAP_JSON__", compact(geo))
           .replace("__SPECIAL_JSON__", compact(specials)))
assert "__TIMETABLE_JSON__" not in body and "__MAP_JSON__" not in body and "__SPECIAL_JSON__" not in body

# title, fonts and styles come before the app markup; they belong in <head>
split = body.index('<div class="app">')
standalone = (
    '<!doctype html>\n<html lang="zh-Hant">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    '<meta name="description" content="依台灣高鐵 2026/2/2 起適用時刻表，在台灣地圖上推算南港—左營列車位置，週一到週日各自套用不同班表。">\n'
    + body[:split] + "</head>\n<body>\n" + body[split:] + "\n</body>\n</html>\n"
)
dist = ROOT / "dist"
dist.mkdir(exist_ok=True)
(dist / "index.html").write_text(standalone, encoding="utf-8")
(dist / "artifact.html").write_text(body, encoding="utf-8")
print(f"dist/index.html + dist/artifact.html written: {len(body.encode('utf-8')) / 1024:.1f} KB, {len(tt)} regular trains ({sum('a' in t for t in tt)} with arrival times), " + ", ".join(f"{p['name']} {len(p['trains'])} {'added ' if p.get('mode') else ''}trains ({sum('a' in t for t in p['trains'])} with arrival times)" for p in specials))
