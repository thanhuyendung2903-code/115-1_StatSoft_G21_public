# 獨立重跑紀錄（G21）

依課程指引第 08 節「獨立重跑驗收」：交件前由非主要作者以全新資料夾下載固定版本，依 README 建立環境並重跑，記錄測試者、日期、環境、版本、指令、結果與失敗修正。

本紀錄依組員實際執行的終端機畫面、PowerShell 紀錄檔與對話整理；標示【待填】處須由執行者補上，不以推測填寫。

## 一、基本資料

| 項目 | 內容 |
|---|---|
| 測試者（非主要作者） | 湯愛蘭。v16 主要由黄琬鎔與 AI 完成，湯愛蘭未參與該版本的程式修改 |
| 對照執行者 | 黄琬鎔（主要作者，用於比對與修正） |
| 日期 | 2026-12-22 晚間至 2026-12-23 凌晨 |
| 來源 | GitHub 私人 repo `115-1_StatSoft_G21`（2026-12-22 重新建立） |
| 版本 | 第一輪：commit `fa4ee37`（Initial commit）；最終輪：commit `7ff4e49` 之後（已移除 setwd）的 GitHub 版本；交件版本為標籤 `final-v1.0` |
| 測試者電腦 | Windows（NT 10.0.26300）、Windows PowerShell 5.1.26100、Node.js v26.15.1；系統預設 Python 3.15.3，專案環境以 `py -3.13 -m venv .venv` 建立（Python 3.13）；R 4.6.0（2026-04-24 ucrt） |
| 資料夾 | 前幾輪：`C:\statsoft_repro\G21_budget_sim`；最終輪：`C:\Users\ASUS\Downloads\115-1_StatSoft_G21`（自 GitHub 取得修正後版本） |
| 資料 C、D | 不在 repo 中，依 README「資料 C、D 的取得方式」另行下載並放入 `data\raw\`；清理後 2,555 天、84 個完整月份，與作者端相同 |

## 二、執行過程、錯誤與修正

| 輪次 | 時間 | 執行者與電腦 | 指令 | 結果 | 原因 | 修正 |
|---|---|---|---|---|---|---|
| 1 | 12-22 約 23:20 | 湯愛蘭 | `python -m pytest tests -q` | 93 passed、2 failed（`test_calculator_js_matches_python`、`test_calculator_js_rejects_bad_budget`，`SyntaxError: Invalid or unexpected token`）；之前另遇 SciPy 原生模組無法載入，已自行排除 | repo 的 `.gitattributes`（`* text=auto`）使 Windows 取得的檔案換行為 CRLF；測試抽取 `// SIM-START` 後 JavaScript 的寫法不認得 `\r`，把中文註解當成程式碼執行 | 修改 `tests/test_v2_and_categories.py` 的抽取方式，使 LF 與 CRLF 皆可；**未修改任何 assertion、未改為 skip**。以 CRLF 檔案驗證為 95 passed |
| 2 | 12-22 23:58、12-23 00:15 | 湯愛蘭 | `Start-Transcript` 後執行 `Rscript …`、`run_all.bat` | 紀錄檔沒有任何輸出，整段約 2 秒結束，無法判斷是否執行 | Windows PowerShell 5.1 的 `Start-Transcript` 不記錄外部程式（python、Rscript、cmd）的輸出；且 R 排在 Python 之前，所需的 `daily.csv`、`brier_all.csv` 尚未產生 | 新增 `repro.ps1`：先跑 Python 再跑 R，以 `Tee-Object` 保存完整輸出，並記錄版本、資料雜湊與產出檔案 |
| 3 | 12-23 約 00:08 | 黄琬鎔（對照） | `python -m pytest tests -q` | 1 failed、88 passed、6 skipped（`test_javascript_rejects_nonfinite_inputs`，`FileNotFoundError: [WinError 2]`） | 該電腦未安裝 Node.js；其他 6 項 JavaScript 測試會自動略過，此項缺少略過條件 | `tests/test_input_validation_round2.py` 加上「沒有 Node.js 就略過」；並安裝 Node.js |
| 4 | 12-23 00:13 | 黄琬鎔（對照） | `python -m pytest tests -q` | **95 passed**（另有 462 個 pandas 未來版本的 `Pandas4Warning`，不影響結果） | — | — |
| 5 | 12-23 約 00:22 | 湯愛蘭 | `.\repro.ps1`（內含 `run_all.bat`） | `Error in setwd("C:/115-1_StatSoft_G21") : cannot change working directory`，執行中止 | `R/backtest.R` 第 12 行與 `R/check.R` 第 3 行含寫死的作者電腦路徑（主要作者在 RStudio 執行時加入並存檔） | 刪除兩行 `setwd`；R 一律從專案根目錄執行 |
| 6 | 12-23 約 00:33 | 黄琬鎔（對照） | `Rscript R/check.R` | `Rscript` 無法辨識 | R 已安裝，但 `bin` 資料夾不在 PATH | 改用完整路徑 `"C:\Program Files\R\R-4.6.1\bin\Rscript.exe"` 或在 RStudio Console 執行；README 補充 PATH 設定 |
| 7 | 12-23 約 00:36 | 黄琬鎔（對照） | R `check.R`、`backtest.R` | 執行完成；`output/improved/r_vs_python.csv` 第 5、10、15、20 天 pass 皆為 TRUE（R 0.221／0.214／0.180／0.169，Python 0.220／0.214／0.180／0.168；過去超支比例 R 0.2456、Python 0.246） | — | — |
| 8（最終） | 12-23 00:54–00:56 | 湯愛蘭 | `py -3.13 -m venv .venv`、`pip install -r requirements.txt`、`run_all.bat`、`Rscript R\check.R` | **通過**。清理：每日表 2,555 列、每月表 84 列；pytest **95 passed**；`報告.docx` 已產生；R `backtest.R` 已知答案測試通過（理論 0.4278、模擬 0.4268），R 與 Python 逐來源比對 39／40 組在容差內；R `check.R` 第 5、10、15、20 天 pass 皆為 TRUE（R 0.221／0.214／0.180／0.169）；`run_all` 顯示「全部完成」。產出檔案與紀錄另存於 `repro_evidence\`（`g21_repro_success_20261223_005217.log` 與 `backtest_by_source.csv`、`brier_all.csv`、`r_vs_python.csv`、`R_sessionInfo.txt`、`r_backtest_summary.csv` 等複本） | 唯一超出容差的一組：預算 1.0 倍、第 10 天、來源 D，R 與 Python 的 Brier 差 −0.0108（容差 0.01）。D 只有 6 個測試月，屬兩種語言亂數不同造成的模擬誤差；合併結果（`check.R`）4／4 通過 | 不需修正，照實記錄 |
| 附記 | 12-23 00:54、00:56 | 湯愛蘭 | `R --version`；以 PowerShell `Set-Content -Encoding UTF8` 改寫 `R\backtest.R` 後再執行 | `R --version` 出現 `Cannot locate the history`；改寫後 `backtest.R` 出現 `Error: unexpected input` | PowerShell 內建別名 `r` 代表 Invoke-History；PowerShell 5.1 的 `-Encoding UTF8` 會在檔頭加入 BOM，R 無法解析 | 以 `Remove-Item Alias:r` 或完整路徑 `R.exe` 執行；改寫的 `backtest.R` 已用備份 `backtest.R.bak` 還原，不提交到 repo（修改 R 檔請用 VS Code） |

## 三、本次重跑發現並修正的問題

| 問題 | 影響 | 修正檔案 |
|---|---|---|
| 測試在 Windows CRLF 下抽取 JavaScript 失敗 | 從 GitHub 下載的 Windows 使用者出現 2 個假失敗 | `tests/test_v2_and_categories.py` |
| 沒有 Node.js 時有一項測試報錯而非略過 | 未安裝 Node.js 的電腦出現 1 個假失敗 | `tests/test_input_validation_round2.py` |
| R 檔寫死作者電腦路徑 | 其他電腦完全無法執行 R 檢核 | `R/check.R`、`R/backtest.R` |
| PowerShell 5.1 紀錄檔不含外部程式輸出 | 重跑證據無法保存 | 新增 `repro.ps1` |
| `Rscript` 不在 PATH | `run_all.bat` 略過 R 檢核 | README「已知問題」 |
| PowerShell 別名 `r` 與 R 衝突；PowerShell 5.1 寫檔加 BOM | `R --version` 無法執行；改寫後的 R 檔無法解析 | README「已知問題」 |

以上修正都沒有改變分析方法、資料或測試條件；計算結果與修正前相同。

## 四、確定性與無法完全一致的步驟

- 確定性：清理、回測、情境分析與網頁皆使用固定亂數種子（見 README「亂數與模擬次數」），同一套件版本下重跑結果完全相同。
- 可能不同：R 與 Python 的亂數產生器不同，只比對到容差內（逐月抽樣 Brier 差 < 0.01）；不同套件版本可能使 Brier 在 ±0.01 內變動；pandas 新版將移除 `dayofweek`，目前僅出現警告。
- 資料 C、D 需自行下載，版本以 README 的 SHA-256 確認。

## 五、結論

**通過。** 非主要作者在自己的電腦上，從 GitHub 取得修正後的版本，依 README 建立環境並完整重跑：Python 流程、95 項測試與 R 交叉檢核皆完成，主要數字（每日表 2,555 列、84 個月份、逐月抽樣 Brier 0.169、90% 涵蓋率 0.908、第 10 天類別模式 Brier 0.225）與主要作者的結果一致。

重跑過程發現並修正 5 個可重現性問題（見第三節），均未改變分析方法、資料或測試條件。

測試者確認：湯愛蘭　日期：2026-12-23
