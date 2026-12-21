# 台灣高鐵動態系統

線上版：<https://ctyangthu.github.io/thsr-live/>

依台灣高鐵〈2026/2/2 起適用時刻表〉，在台灣地圖上推算南港—左營 12 站之間每一班列車的位置，以 N700ST 新世代列車呈現。

## 功能

- **依星期套用班表**：每日固定 131 班，其餘車次只在指定星期行駛，所以每天班次不同（一 156、二 149、三 149、四 158、五 179、六 161、日 182）。
- **特別疏運班表**：指定日期落在疏運期間時，改用該期間的時刻表。目前收錄〈2026 選舉疏運時刻表〉（11/27–11/30，各日 205／171／192／160 班，其中 11/27 另含 10 班深夜紅眼班次，最晚 01:59 抵達左營）、〈2026 行憲紀念日疏運時刻表〉（12/24–12/28，各日 192／187／179／194／157 班，含 12/21 公告 12/26 增開的 1563 與 12/27 增開的 1575）與〈2027 元旦疏運時刻表〉（12/31–1/4，各日 191／196／172／192／157 班）。運行概況只列出尚未結束的疏運期間。
- **週末增班**：〈11/6–12/20 週末短期增班〉附表的 42 個車次（184 車次日，已扣除 11/5 公告取消的 1331、1324），在當天的星期班表之外另外加開，標示「增班」。另收錄高鐵官網時刻查詢中 12/18 加開、附表未列的 1269；1575 在 12/18、12/20 依官網查詢（22:30 發車，與 8/12 公告的週五、週日 1575 相同），附表列的 23:00 每站停靠版本只用於其餘日期。12/16 公告 12/19 起至 1/30 每週六加開南港—台中半程車 1518、1526、1563，12/19 收錄在這個增班期間，2027 年的日期收錄在〈2027 年初週末增班〉。
- **2027 年初週末增班**：12/17 公告的週五、週日夜間 1575（1/8–3/14 指定的 16 天），以及 12/16 公告的週六 1518、1526、1563（1/9、1/23、1/30），共 4 個車次、25 車次日。公告另列 1/16，但 12/20 官網時刻查詢當天查無這三班，暫不收錄；1/8–1/10、1/15–1/17 其餘車次與官網查詢逐班相符。公告註明遇疏運期依疏運期計畫；日後收錄的疏運時刻表若涵蓋其中日期，要把那些日期從增班資料移除（建置會檢查並擋下重疊）。
- **即時與模擬**：預設使用台灣現在時間；可切換星期、指定日期、拖曳時間軸，並以 1×–900× 播放。凌晨 3 點前仍算前一天的班表，跨午夜的末班車與紅眼班次會繼續顯示。
- **地圖**：可拖曳與縮放，列車依實際靠左行駛，南下橘色、北上藍色，虛框表示停靠中。
- **到站與離站分開**：每一班車每一站都有到站、離站兩個時間（始發站只有離站，終點站只有到站），取自高鐵官網時刻查詢。2026/12/16–2027/1/4 共 17 天（常態七個星期、週末增班、行憲與元旦疏運）的 2,980 車次日已逐班核對車次、停靠站、離站與到站時刻，頁面顯示也逐班比對過。2026/12/20 複查 12/21–1/10 間的 17 天（常態七個星期改取沒有週末增班的日期）共 2,949 車次日，車次、停靠站與離站時刻全部相符，12 班車的到站時刻更新 1–2 分鐘。少數車次在不同日子的到站時間差 1–2 分鐘（離站相同），依當天套用。
- **列車詳情**：各站到站／離站兩欄、停靠或不停靠、已通過／未通過、下一站與到站時間、估算時速、行駛日。
- **車站看板**：各站南下／北上接下來的列車，分列到站、離站；終點在本站的列車也列出。
- **時刻表**：每格上排為到站、下排為離站；南下／北上、本日行駛篩選、車次搜尋。

## 限制

- 列車位置依時刻表推算（停站時間依官方到站與離站時刻，站間加減速為估算；時刻只公布到分鐘，以該分鐘的第 30 秒到站與離站），不含誤點等即時資訊。
- 官網時刻查詢只能查今天以後的日期。已過的 2026 選舉疏運（11/27–11/30），以及只在 12/13 以前行駛的週末增班車次，到站時間以「≈」標示，為依停站 1 分鐘的估計；週末增班車次在 12/18–12/20 也有行駛者，過去日期沿用這幾天查到的到站時間。
- 只收錄上列三期疏運時刻表；之後公告的疏運時刻表由每日檢查加入（見 `../transit-watch/`）。當日才公告的加開全車自由座列車不會事先列入。
- N700ST 依新聞報導預計 2027 年 7 月 1 日投入營運；本系統以 N700ST 呈現所有車次。

## 專案結構

```
src/app.html                      網頁原始碼（資料以佔位字串嵌入）
data/timetable-2026-02-02.json    由官方 PDF 解析出的 214 個車次與行駛日
data/counties-10t.json            縣市界 TopoJSON（taiwan-atlas）
data/map.json                     投影並簡化後的地圖路徑
data/specials.json                特別疏運期間設定（時刻表檔、加開班次、公告連結）
data/special-2026-election.json   2026 選舉疏運時刻表（228 車次，含各車次行駛日期）
data/special-2026-constitution.json  2026 行憲紀念日疏運時刻表（230 車次）
data/special-2027-newyear.json    2027 元旦疏運時刻表（228 車次，跨年）
data/special-2026-11-27-redeye.json  11/27 紅眼班次公告（10 車次）
data/special-2026-weekend.json    11/6–12/20 週末增班附表（42 車次，各有行駛日期）
data/special-2026-12-18-extra.json  12/18 加開 1269（取自官網時刻查詢）
data/special-2026-12-19-saturday.json  12/19 週六加開 1518、1526、1563（12/16 公告，取自官網時刻查詢）
data/special-2026-12-26-extra.json  12/26 增開 1563、12/27 增開 1575（12/21 公告，取自官網時刻查詢）
data/special-2026-weekend-1575.json  12/18、12/20 的 1575（取自官網時刻查詢，取代附表版本）
data/special-2027-weekend.json    2027 年 1–3 月週五、週日增開 1575（12/17 公告，16 天）
data/special-2027-saturday.json   2027 年 1 月週六加開 1518、1526、1563（12/16 公告，3 天，不含官網查無的 1/16）
data/arrivals.json                各車次各站的官方到站時刻（常態時刻表依星期、其餘依日期）
tools/parse_timetable.py          解析高鐵時刻表 PDF（需要 pdfplumber）
tools/parse_special.py            解析疏運時刻表 PDF（行駛日為日期）
tools/parse_announcement.py       解析高鐵公告網頁中的車次表
tools/parse_weekend.py            解析增開班次附表 PDF（行駛日可跨行、可為區間）
tools/train_from_search.py        把只出現在官網時刻查詢的車次轉成時刻表檔
tools/fetch_arrivals.py           從高鐵官網時刻查詢抓各站到站與離站時刻（逐日、快取）
tools/build_arrivals.py           逐班核對時刻並產生 data/arrivals.json
tools/build_map.py                產生 data/map.json
tools/build.py                    組出 dist/index.html
```

## 建置

```bash
python3 tools/build.py
```

產出的 `dist/index.html` 可直接用瀏覽器開啟。推送到 `main` 後，GitHub Actions 會自動建置並部署到 GitHub Pages。

更新時刻表時，先下載新的 PDF，再執行：

```bash
python3 tools/parse_timetable.py 新時刻表.pdf data/timetable-2026-02-02.json
python3 tools/build.py
```

加入疏運時刻表：解析 PDF 與公告網頁後，在 `data/specials.json` 新增一筆期間設定，再重新建置。

```bash
python3 tools/parse_special.py 疏運時刻表.pdf data/special-XXXX.json
python3 tools/parse_announcement.py 公告.html 2026 data/special-XXXX-extra.json
python3 tools/build.py
```

更新到站時刻（例如加入疏運時刻表、或每週複查）：

```bash
python3 tools/fetch_arrivals.py 快取資料夾 site.json 2026-12-16 2026-12-17 …   # 每個日期約 60 次查詢
python3 tools/build_arrivals.py site.json data/arrivals.json                    # 有 PROBLEM 就先查明
python3 tools/build.py
```

注意：官網查某一天時，也會列出前一晚跨午夜的列車（RunDate 為前一天），`fetch_arrivals.py` 已排除。`build_arrivals.py` 若列出「on THSR's search but not in our timetable」，通常是另有增班或疏運公告：增班附表用 `parse_weekend.py` 解析後在 `data/specials.json` 加一筆 `"mode": "add"`；查不到公告的車次用 `train_from_search.py` 從查詢結果產生，放進 `extras`（`"replaces": true` 表示取代同車次在那幾天的附表版本）。

## 資料來源

- 時刻表：[台灣高鐵〈2026/2/2 起適用時刻表〉與各期疏運時刻表](https://www.thsrc.com.tw/ArticleContent/a3b630bb-1066-4352-a1ef-58c7b4e8ef7c)
- 到站時刻：[高鐵官網時刻表與票價查詢](https://www.thsrc.com.tw/ArticleContent/a3b630bb-1066-4352-a1ef-58c7b4e8ef7c)（查詢「起站→某站」所回傳的抵達時間）
- 週末增班：[台灣高鐵11/6~12/20實施週末短期增班](https://www.thsrc.com.tw/ArticleContent/eede9f9f-f46a-4235-8120-02676587ed79)（附表）、[取消 12/4、12/11、12/18 之 1331、1324 車次](https://www.thsrc.com.tw/ArticleContent/f896f0fd-d5f7-4e5a-acf9-c2994614b777)、[週五、週日夜間增開 1575 車次](https://www.thsrc.com.tw/ArticleContent/789c40a1-2dbd-4655-b47f-89de4037716b)、[2027 年 1–3 月週五、週日增開 1575](https://www.thsrc.com.tw/ArticleContent/fa49536b-379b-4bc9-b0bb-44f81806017a)、[每週六再增 3 班](https://www.thsrc.com.tw/ArticleContent/e1bba232-34f1-4448-afce-4bf9499ad780)
- 紅眼班次：[11/27(五)提供10班「紅眼班次」全面77折](https://www.thsrc.com.tw/ArticleContent/25425adb-288e-4a11-95ea-71e45184c4be)
- 行憲紀念日疏運增開：[12/26、27增開晚間車次將於12/22開放預售](https://www.thsrc.com.tw/ArticleContent/f340f7b9-9560-4004-a2ca-07f5122d1c40)
- 地圖：[taiwan-atlas](https://github.com/dkaoster/taiwan-atlas)（原始資料為內政部國土測繪中心開放資料）
