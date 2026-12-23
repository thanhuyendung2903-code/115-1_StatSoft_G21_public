# 授權清單
見 data_dictionary.md 與 repro/data/raw/NOTICE.md。
公開範圍（2026-12-23 定案）：資料 C、D 視為**不可公開**。公開網站與公開 ZIP 只放只含 A、B 的計算機 `site/calculator_public.html`（網站上檔名為 `assets/calculator.html`）。
字型：Google Fonts（Inter、Space Grotesk、Noto Sans TC）。
程式授權：程式未另附開源授權，保留所有權利，僅供課程評閱與瀏覽。

補充（2026-12-16）：site/calculator.html 內嵌「各類別每日支出（已標準化）」，其中含由資料 C、D 彙整的數值；這兩份資料不得重新散布。（2026-12-23 起改為另產生只含 A、B 的公開版，見下方定案。）

## 2026-12-21 公開許可（組員回覆）——已撤回
組員（G21）曾回覆：資料 C、D 可以使用，並可公開。但這只是組內意見，不是資料提供者的授權（C 的授權欄為 Other 且沒有條款，D 沒有授權），所以不能作為公開依據。

## 2026-12-23 定案：C、D 不公開
- 不向教師另行申請，直接視為不可公開。
- 原始檔、`data/processed/`、四份資料版計算機 `site/calculator.html`、含 C、D 逐月數值的預測檔，都只留在私人 repo 與給教師的資料。
- 公開網站只放 `python/05_build_site.py --public` 產生的 A、B 版計算機。
- 公開 ZIP 由 `python/12_make_public_zip.py` 產生：不含四份資料版計算機，逐月預測檔只留 A、B 的列。
- 報告、投影片與網頁上的彙總數字（Brier 分數、涵蓋率、各來源摘要）屬於分析結果，不是資料本身，可以公開。
