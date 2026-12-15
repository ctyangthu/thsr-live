"""Fetch every train's arrival and departure time at each stop from THSR's timetable search.

    python3 tools/fetch_arrivals.py CACHE_DIR OUT.json 2026-12-16 2026-12-17 ...

THSR's timetable PDFs, and the StationInfo list the search returns, give one time per stop:
the departure (the terminus shows its arrival). The search's DestinationTime, however, is the
arrival time at the station searched to (0803 南港→台中: DestinationTime 07:30, StationInfo 台中
07:32). So for each date this queries every station a train starts from to every later station,
and records per train and stop: dep (StationInfo) and arr (DestinationTime of the query ending there).
To spot trains we do not know about, it also queries each station to the end of the line.

Responses are cached in CACHE_DIR (one file per date, origin, destination), so a rerun only fetches
what is missing. Requests are spaced out; the endpoint is the one the THSR website itself calls.
Output: {date: {"S"|"N": {train_no: {"stops": {station_index: {"dep", "arr"}}}}}}
"""
import json, pathlib, sys, time, urllib.parse, urllib.request

URL = "https://www.thsrc.com.tw/TimeTable/Search"
CODES = ["NanGang", "TaiPei", "BanQiao", "TaoYuan", "XinZhu", "MiaoLi", "TaiZhong", "ZhangHua", "YunLin", "JiaYi", "TaiNan", "ZuoYing"]
ZH = ["南港", "台北", "板橋", "桃園", "新竹", "苗栗", "台中", "彰化", "雲林", "嘉義", "台南", "左營"]
ORIGINS = {"S": [0, 1, 6], "N": [11, 6]}   # stations trains start from (2026 timetables)
PAUSE = 0.35


def query(cache, date, o, d):
    f = cache / f"{date}_{o:02d}_{d:02d}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    day = date.replace("-", "/")
    body = urllib.parse.urlencode({"SearchType": "S", "Lang": "TW", "StartStation": CODES[o], "EndStation": CODES[d],
                                   "OutWardSearchDate": day, "OutWardSearchTime": "00:00",
                                   "ReturnSearchDate": day, "ReturnSearchTime": "00:00", "DiscountType": ""}).encode()
    req = urllib.request.Request(URL, data=body, headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/x-www-form-urlencoded"})
    waits = [3, 10, 20, 40, 60]  # network hiccup or a short outage: back off and retry
    for attempt in range(len(waits) + 1):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
            break
        except Exception as e:
            if attempt == len(waits):
                raise
            print(f"  retry {date} {ZH[o]}→{ZH[d]} in {waits[attempt]}s: {e}", file=sys.stderr)
            time.sleep(waits[attempt])
    if not data.get("success"):
        raise SystemExit(f"search failed {date} {ZH[o]}→{ZH[d]}: {str(data)[:200]}")
    f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    time.sleep(PAUSE)
    return data


def main(cache, out_path, dates):
    cache = pathlib.Path(cache); cache.mkdir(parents=True, exist_ok=True)
    out = json.loads(pathlib.Path(out_path).read_text(encoding="utf-8")) if pathlib.Path(out_path).exists() else {}
    for date in dates:
        res = {"S": {}, "N": {}}
        for dirn in "SN":
            line = list(range(12)) if dirn == "S" else list(range(11, -1, -1))
            pairs = {(o, d) for o in ORIGINS[dirn] for d in line if line.index(d) > line.index(o)}
            pairs |= {(o, line[-1]) for o in line[:-1]}          # discovery: every station to the end of the line
            for o, d in sorted(pairs, key=lambda p: (line.index(p[0]), line.index(p[1]))):
                for it in query(cache, date, o, d)["data"]["DepartureTable"]["TrainItem"]:
                    # a date's search also lists the previous night's trains that arrive after midnight
                    # (RunDate = the day before, IsCrossNight); they belong to that day's own search
                    if it.get("RunDate") and it["RunDate"].replace("/", "-") != date:
                        continue
                    tr = res[dirn].setdefault(it["TrainNumber"].lstrip("0"), {"stops": {}})
                    for s in it["StationInfo"]:
                        if s["Show"] and s["DepartureTime"]:
                            tr["stops"].setdefault(str(int(s["StationNo"]) - 1), {})["dep"] = s["DepartureTime"]
                    tr["stops"].setdefault(str(d), {})["arr"] = it["DestinationTime"]
                    if it.get("IsCrossNight"):
                        tr["crossNight"] = True
            print(f"{date} {dirn}: {len(pairs)} queries, {len(res[dirn])} trains", file=sys.stderr, flush=True)
        out[date] = res
        pathlib.Path(out_path).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
