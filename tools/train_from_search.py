"""Turn trains found only on THSR's timetable search into a timetable file (for data/specials.json "extras").

    python3 tools/train_from_search.py SITE.json OUT.json "title" DATE:NO [DATE:NO ...]

SITE.json comes from tools/fetch_arrivals.py. Each train gets the departure time at every stop
(the terminus: its arrival), "─" where it passes a station and null outside its route, like the
timetables parsed from THSR's PDFs. The same train number on several dates must keep the same times.
"""
import json, sys


def main(site_path, out_path, title, specs):
    site = json.load(open(site_path, encoding="utf-8"))
    trains = {}
    for spec in specs:
        date, no = spec.split(":")
        dirn = next(d for d in "SN" if no in site[date][d])
        stops = site[date][dirn][no]["stops"]
        order = list(range(12)) if dirn == "S" else list(range(11, -1, -1))
        served = [i for i in order if str(i) in stops]
        t = [None] * 12
        for k, i in enumerate(order[order.index(served[0]):order.index(served[-1]) + 1]):
            s = stops.get(str(i))
            t[i] = "─" if not s else (s["arr"] if i == served[-1] else s["dep"])
        if no in trains:
            if trains[no]["t"] != t:
                raise SystemExit(f"{no}: times differ between {trains[no]['dates']} and {date}")
            trains[no]["dates"].append(date)
        else:
            trains[no] = {"no": no, "dir": dirn, "dates": [date], "t": t}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"title": title, "source": "https://www.thsrc.com.tw/TimeTable/Search", "trains": list(trains.values())},
                  f, ensure_ascii=False, indent=1)
    for t in trains.values():
        print(t["no"], t["dir"], t["dates"], t["t"], file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
