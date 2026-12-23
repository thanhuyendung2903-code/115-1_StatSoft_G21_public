"""12_make_public_zip.py — 產生可公開的交件 ZIP（資料 C、D 不公開）。

做法：用 git archive 取出指定版本（預設標籤 final-v1.0），再
  1. 刪除四份資料版計算機 site/calculator.html（只留 site/calculator_public.html）；
  2. 逐月預測檔只留資料 A、B 的列；
  3. 確認 ZIP 裡沒有 C、D 原始檔與 data/processed/。
執行（專案根目錄）：python python/12_make_public_zip.py [版本，預設 final-v1.0]
輸出：115-1_StatSoft_G21_Final_v1.zip
"""
import io
import subprocess
import sys
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = sys.argv[1] if len(sys.argv) > 1 else "final-v1.0"
OUT = ROOT / "115-1_StatSoft_G21_Final_v1.zip"
PREFIX = "115-1_StatSoft_G21/"
DROP = {"site/calculator.html"}
FILTER_AB = {"output/backtest_predictions.csv", "output/improved/category_preset_validation_predictions.csv"}
FORBIDDEN = ("data/processed/", "data/raw/C_", "data/raw/D_")

raw = subprocess.run(["git", "archive", "--format=zip", REF], cwd=ROOT, capture_output=True, check=True).stdout
with zipfile.ZipFile(io.BytesIO(raw)) as src, zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as dst:
    for info in src.infolist():
        name = info.filename
        if info.is_dir() or name in DROP:
            continue
        assert not name.startswith(FORBIDDEN), f"不可公開的檔案：{name}"
        data = src.read(name)
        if name in FILTER_AB:
            df = pd.read_csv(io.BytesIO(data))
            data = df[df.source.isin(["A", "B"])].to_csv(index=False).encode("utf-8")
        dst.writestr(PREFIX + name, data)
    assert "site/calculator_public.html" in src.namelist(), "請先產生並 commit site/calculator_public.html"
print(f"{OUT.name} 已產生（版本 {REF}，{OUT.stat().st_size / 1024 / 1024:.1f} MB）")
