"""05_build_site.py — 把各消費類別的每日支出嵌入網頁，產生 site/calculator.html（可離線開啟，不需要伺服器）。

資料來自 07_category_data.py（data/processed/daily_category.csv、output/category_presets.csv）。
網頁裡每個類別一列，可自己輸入金額；「典型參考金額」只在未輸入類別時當預設支出型態。
執行：python python/05_build_site.py            → site/calculator.html（四份資料，僅供組內與教師）
      python python/05_build_site.py --public   → site/calculator_public.html（只含資料 A、B，可公開）
資料 C、D 的授權不允許重新散布，而網頁內嵌的是各來源每日的類別支出（已標準化），屬於衍生資料，
所以公開網站只放 --public 版本。
"""
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SCALE = 23158      # 07_category_data.py 印出的換算單位（元／月）；若資料改變請同步（測試會檢查）


PUBLIC_SOURCES = ["A", "B"]      # 授權允許重新散布的資料（A：Apache 2.0，B：CC0）


def public_presets(dc: pd.DataFrame, pre: pd.DataFrame) -> pd.DataFrame:
    """只用資料 A、B 重算典型參考金額與平均月支出；兩份資料都沒有的類別刪除。"""
    spec = importlib.util.spec_from_file_location("cat", ROOT / "python/07_category_data.py")
    cat = importlib.util.module_from_spec(spec); spec.loader.exec_module(cat)
    names = list(cat.CATS)
    mon = dc.groupby(["source", "month"])[names].sum()
    per = mon.groupby("source")[names].mean()
    rows = []
    for r in pre.itertuples():
        srcs = [s for s in cat.CATS[r.category][1] if s in PUBLIC_SOURCES and per.loc[s, r.category] > 0]
        if not srcs:
            continue
        typical = float(round((per.loc[srcs, r.category] * SCALE).median(), -2))
        rows.append(dict(category=r.category, group=r.group, typical=typical, mu=mon[r.category].mean(),
                         taiwan_monthly=r.taiwan_monthly))
    return pd.DataFrame(rows)


def build_profiles(public: bool = False) -> dict:
    dc = pd.read_csv(ROOT / "data/processed/daily_category.csv")
    pre = pd.read_csv(ROOT / "output/category_presets.csv")
    if public:
        dc = dc[dc.source.isin(PUBLIC_SOURCES)].reset_index(drop=True)
        pre = public_presets(dc, pre)
    months = [g.index.tolist() for _, g in dc.groupby(["source", "month"], sort=True)]   # 每個月份的日列索引
    cats = [dict(n=r.category, g=int(r.group == "非必要"), typ=int(r.typical),
                 mu=float(r.mu), tw=int(r.taiwan_monthly) if pd.notna(r.taiwan_monthly) else 0) for r in pre.itertuples()]
    return {"S": SCALE, "cats": cats, "months": months, "y": [dc[c.get("n")].round(4).tolist() for c in cats]}


if __name__ == "__main__":
    public = "--public" in sys.argv
    html = (ROOT / "site/template.html").read_text(encoding="utf-8")
    loso = pd.read_csv(ROOT / "output/improved/category_mode_loso.csv", index_col=0)
    by = pd.read_csv(ROOT / "output/improved/category_mode_loso_by_source.csv", index_col=0)
    preset = pd.read_csv(ROOT / "output/improved/category_preset_validation.csv")
    preset10 = preset[preset.day == 10].set_index("profile")
    for k, v in {"__L10__": f"{loso.loc[10, 'brier_category_mode']:.3f}", "__B10__": f"{loso.loc[10, 'brier_base_rate']:.3f}",
                 "__LD__": f"{by.loc['D', 'brier_category_mode']:.3f}", "__BD__": f"{by.loc['D', 'brier_base_rate']:.3f}",
                 "__PTM10__": f"{preset10.loc['typical', 'brier_preset']:.3f}"}.items():
        html = html.replace(k, v)
    assert html.count("__PROFILES__") == 1
    html = html.replace("__PROFILES__", json.dumps(build_profiles(public), ensure_ascii=False, separators=(",", ":")))
    out = "site/calculator_public.html" if public else "site/calculator.html"
    if public:
        note = ('<p class="lede" style="font-size:14px">公開版：資料 C、D 的授權不允許重新散布，本頁只內嵌資料 A、B 的每日消費模式，'
                '機率會與完整版不同；頁面上的驗證數字來自四份資料的完整分析。</p>\n')
        i = html.index('<p class="lede">'); j = html.index("</p>", i) + 4
        html = html[:j] + "\n" + note + html[j:]
    (ROOT / out).write_text(html, encoding="utf-8")
    print(f"{out} 已產生（{len(html) / 1024:.0f} KB）")
