"""Parse THSR's 增開班次 annex PDF (e.g. 11/6 至 12/20 期間增開班次) into JSON.

    python3 tools/parse_weekend.py <pdf> <year> <out.json>

Unlike the 疏運 timetables, these trains are added to the weekly timetable on the dates
listed in the 行駛日 column. That cell may span several lines around the train's row:
"11/6,8,13," / "15,20,22," / "12/4,6,11," / "13,18,20"; a bare day keeps the last month,
and "12/4-5" or "11-12" are ranges. Page 1 is 南下, page 2 北上; times go to the station
column whose heading they sit under, "→" = passes without stopping, empty = off the route.
"""
import sys, re, json, datetime, pdfplumber

ZH = ["南港", "台北", "板橋", "桃園", "新竹", "苗栗", "台中", "彰化", "雲林", "嘉義", "台南", "左營"]


def expand(text, year):
    out, month = [], None
    for part in [p for p in re.split(r"[,，、]\s*", text) if p]:
        m = re.fullmatch(r"(?:(\d{1,2})/)?(\d{1,2})(?:-(\d{1,2}))?", part.strip())
        if not m:
            raise SystemExit(f"cannot read dates {text!r} (part {part!r})")
        month = int(m[1]) if m[1] else month
        if month is None:
            raise SystemExit(f"day without a month in {text!r}")
        for day in range(int(m[2]), int(m[3] or m[2]) + 1):
            out.append(datetime.date(year, month, day).isoformat())
    return sorted(set(out))


def parse_page(page, year):
    words = page.extract_words()
    head = {w["text"]: w for w in words if w["text"] in ZH + ["車次", "行駛日"]}
    if not all(z in head for z in ZH + ["車次"]):
        raise SystemExit("station headings not found")
    hy = head["車次"]["top"]
    cols = {ZH.index(z): (head[z]["x0"] + head[z]["x1"]) / 2 for z in ZH}
    order = sorted(cols, key=cols.get)
    dirn = "S" if order[0] == 0 else "N"
    nox = (head["車次"]["x0"], head["車次"]["x1"])
    body = [w for w in words if w["top"] > hy + 5 and not w["text"].startswith("依")]
    rows = [w for w in body if re.fullmatch(r"\d{3,4}", w["text"]) and nox[0] - 6 <= w["x0"] <= nox[1] + 6]
    trains = []
    for r in rows:
        t = [None] * 12
        for w in body:
            if abs(w["top"] - r["top"]) < 2 and w["x0"] > nox[1]:
                st = min(cols, key=lambda i: abs(cols[i] - (w["x0"] + w["x1"]) / 2))
                t[st] = "─" if w["text"] == "→" else w["text"]
        served = [i for i, v in enumerate(t) if v]
        if any(t[i] is None for i in range(served[0], served[-1] + 1)) or any(v != "─" and not re.fullmatch(r"\d\d:\d\d", v) for v in t if v):
            raise SystemExit(f"{r['text']}: odd times {t}")
        trains.append({"no": r["text"].lstrip("0"), "dir": dirn, "top": r["top"], "dates": [], "t": t})
    # 行駛日 cells: a line ending in "," continues on the next line; each cell is centred on its train's row
    cells, cur = [], []
    for w in sorted((w for w in body if w["x1"] < nox[0] - 2), key=lambda w: (round(w["top"]), w["x0"])):
        if cur and abs(cur[-1]["top"] - w["top"]) < 2:
            cur[-1] = {"top": cur[-1]["top"], "text": cur[-1]["text"] + w["text"]}
        else:
            cur.append({"top": w["top"], "text": w["text"]})
        if not cur[-1]["text"].endswith((",", "，")):
            cells.append(cur); cur = []
    if cur:
        raise SystemExit(f"dates cell left open: {cur}")
    for cell in cells:
        mid = (cell[0]["top"] + cell[-1]["top"]) / 2
        tr = min(trains, key=lambda tr: abs(tr["top"] - mid))
        if tr["dates"] or abs(tr["top"] - mid) > 6:
            raise SystemExit(f"dates {[c['text'] for c in cell]} do not sit on one train row (nearest {tr['no']})")
        tr["dates"] = expand("".join(c["text"] for c in cell), year)
    for tr in trains:
        if not tr["dates"]:
            raise SystemExit(f"{tr['no']}: no dates")
        del tr["top"]
    return trains


def main(pdf_path, year, out_path):
    with pdfplumber.open(pdf_path) as pdf:
        title = (pdf.pages[0].extract_text() or "").splitlines()[0].strip()
        trains = [t for page in pdf.pages for t in parse_page(page, int(year))]
    dates = sorted({d for t in trains for d in t["dates"]})
    out = {"title": title, "from": dates[0], "to": dates[-1], "trains": trains}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    by_dir = {d: sum(len(t["dates"]) for t in trains if t["dir"] == d) for d in "SN"}
    print(f"{title}: {len(trains)} trains, {len(dates)} dates {dates[0]}..{dates[-1]}; "
          f"train-days 南下 {by_dir['S']} 北上 {by_dir['N']} (total {sum(by_dir.values())})", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:4])
