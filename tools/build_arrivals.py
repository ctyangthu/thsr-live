"""Check THSR's timetable search against our timetables and write per-stop arrival times.

    python3 tools/build_arrivals.py SITE.json data/arrivals.json

SITE.json comes from tools/fetch_arrivals.py (one or more dates). For every date it compares, train
by train, what the THSR search returns with the timetable we use for that date (the weekly timetable
by weekday plus any extra trains added on that date, or the 疏運 period covering the date):
  - trains missing on either side
  - stopping pattern and every departure time (the terminus: its arrival)
  - arrival times: present at every stop after the origin, after the previous departure, not after
    the departure at the same stop, and the same on every date the train runs
It prints a report and writes {"regular": {no: {"base": arrivals, "by": {day: arrivals}}}, "<period id>": {...}}
where arrivals = 12 × "HH:MM"|null (index = station, 南港 0 … 左營 11; the origin is null), "base" is the
most common and "by" lists the days that differ (weekday 0–6 for the weekly timetable, else the date).
Note: THSR's search for a date also returns the previous night's trains that run past midnight;
tools/fetch_arrivals.py drops them (RunDate). Exit code 1 if any check fails.
"""
import datetime, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ZH = ["南港", "台北", "板橋", "桃園", "新竹", "苗栗", "台中", "彰化", "雲林", "嘉義", "台南", "左營"]


def mins(s):
    h, m = map(int, s.split(":")); return h * 60 + m


def main(site_path, out_path):
    site = json.load(open(site_path, encoding="utf-8"))
    regular = json.load(open(ROOT / "data/timetable-2026-02-02.json", encoding="utf-8"))
    periods, adds = [], []   # 疏運 periods replace the weekly timetable; "add" entries put extra trains on top of it
    for p in json.load(open(ROOT / "data/specials.json", encoding="utf-8")):
        base = json.load(open(ROOT / "data" / p["timetable"], encoding="utf-8"))
        trains = list(base["trains"])
        for ex in p.get("extras", []):
            for t in json.load(open(ROOT / "data" / ex["file"], encoding="utf-8"))["trains"]:
                if ex.get("replaces"):   # takes the place of the same-numbered train on its dates
                    trains = [b if b["no"] != t["no"] else {**b, "dates": [d for d in b["dates"] if d not in t["dates"]]} for b in trains]
                trains.append(t)
        (adds if p.get("mode") == "add" else periods).append((p["id"], base["from"], base["to"], trains))
    out, problems, notes = {}, [], []
    seen_arr = {}   # (timetable, no) -> {weekday or date: arrival list}
    for date in sorted(site):
        per = next((p for p in periods if p[1] <= date <= p[2]), None)
        if per:
            key, expected = per[0], {t["no"]: (per[0], t) for t in per[3] if date in t["dates"]}
        else:
            wd = datetime.date.fromisoformat(date).weekday()
            key, expected = "regular", {t["no"]: ("regular", t) for t in regular if t["days"][wd]}
            for a in adds:
                for t in a[3]:
                    if date in t["dates"]:
                        assert t["no"] not in expected, f"{date}: {t['no']} is both weekly and added"
                        expected[t["no"]] = (a[0], t); key = "regular+" + a[0]
        got = {**site[date]["S"], **site[date]["N"]}
        miss, extra = sorted(set(expected) - set(got), key=int), sorted(set(got) - set(expected), key=int)
        if miss: problems.append(f"{date} {key}: in our timetable but not on THSR's search: {miss}")
        if extra: notes.append(f"{date} {key}: on THSR's search but not in our timetable: {extra}")
        ok = 0
        for no in sorted(set(expected) & set(got), key=int):
            (tkey, t), g = expected[no], got[no]["stops"]
            order = list(range(12)) if t["dir"] == "S" else list(range(11, -1, -1))
            ours = [i for i in order if t["t"][i] not in (None, "─")]
            theirs = [i for i in order if str(i) in g and "dep" in g[str(i)]]
            if ours != theirs:
                problems.append(f"{date} {no}: stops differ, ours {[ZH[i] for i in ours]} THSR {[ZH[i] for i in theirs]}"); continue
            bad = [f"{ZH[i]} {t['t'][i]}≠{g[str(i)]['dep']}" for i in ours if t["t"][i] != g[str(i)]["dep"]]
            if bad:
                problems.append(f"{date} {no}: times differ: {bad}"); continue
            # running clock: a time earlier than the previous one has crossed midnight
            arr, prev, off = [None] * 12, None, 0
            for k, i in enumerate(ours):
                dep = mins(t["t"][i]) + off
                if prev is not None and dep < prev:
                    off += 1440; dep += 1440
                if k > 0:
                    a = g[str(i)].get("arr")
                    if not a:
                        problems.append(f"{date} {no}: no arrival time at {ZH[i]}"); break
                    am = mins(a) + off
                    if am > dep: am -= 1440          # arrived before midnight, leaves after
                    last = k == len(ours) - 1
                    if am <= prev or (last and am != dep):
                        problems.append(f"{date} {no}: arrival {ZH[i]} {a} out of order (departure {t['t'][i]})"); break
                    arr[i] = a
                prev = dep
            else:
                # arrivals can differ by a minute or two between days with the same departures (e.g. a longer
                # stop where another train overtakes), so keep them per weekday (weekly timetable) or per date
                day = str(datetime.date.fromisoformat(date).weekday()) if tkey == "regular" else date
                seen_arr.setdefault((tkey, no), {})[day] = arr
                ok += 1
        print(f"{date} {key:18} ours {len(expected):3}  THSR {len(got):3}  checked {ok:3}", file=sys.stderr)
    varying = []
    for (key, no), by in seen_arr.items():
        arrays = list(by.values())
        base = max(arrays, key=arrays.count)          # the most common day's arrivals
        diff = {d: a for d, a in by.items() if a != base}
        out.setdefault(key, {})[no] = {"base": base, **({"by": diff} if diff else {})}
        if diff:
            name = lambda d: "週" + "一二三四五六日"[int(d)] if key == "regular" else d
            varying.append(f"{key} {no}: " + "; ".join(f"{name(d)} " + ", ".join(f"{ZH[i]} {a[i]}（平常 {base[i]}）" for i in range(12) if a[i] != base[i]) for d, a in sorted(diff.items())))
    for line in varying: notes.append("arrival differs by day: " + line)
    for line in notes: print("NOTE", line, file=sys.stderr)
    for line in problems: print("PROBLEM", line, file=sys.stderr)
    covered = {k: len(v) for k, v in out.items()}
    total = {"regular": len(regular), **{p[0]: len(p[3]) for p in periods + adds}}
    for k, n in covered.items():
        print(f"arrival times for {k}: {n} of {total[k]} trains", file=sys.stderr)
    # keep timetables not queried this time (e.g. a period that has ended and can no longer be searched)
    prev = json.loads(pathlib.Path(out_path).read_text(encoding="utf-8")) if pathlib.Path(out_path).exists() else {}
    doc = {**prev, "source": "https://www.thsrc.com.tw/TimeTable/Search",
           "dates": sorted(set(prev.get("dates", [])) | set(site)), **out}
    pathlib.Path(out_path).write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
