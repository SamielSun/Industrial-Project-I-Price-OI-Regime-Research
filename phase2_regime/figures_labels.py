"""Phase 2 · 两个条件标签的月度占比（折线图 + 汇总表）。

产出
----
data/05_regime/figures/label_states_over_time.png

口径
----
· 每个点 = 该月内该标签占「当月全部 labelled bars」的比例（逐月分母，不累计）。
· 左栏 market volatility：low / mid / high。
· 右栏 funding：negative / neutral / high（含 extreme）；extreme only 为虚线（high 的子集）。
· 表：share 只给均值；具体数值给 mean / median / min / max。
    market 的数值 = 市场上 (high-low)/close 的横截面中位数、24h 平滑后的范围（%）；
    funding 的数值 = 每次结算的费率（bp）。
· 窗口 2022-04 .. 2026-08（53 个月）；2022-03 因缺过去一年历史全为 unknown，剔除。
"""
import glob
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.gridspec import GridSpec

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "data/05_regime/regime_labels/freq=1h"
FEAT = ROOT / "data/02_features/features_1h"
OUT = ROOT / "data/05_regime/figures/label_states_over_time.png"
START, END = "2022-04", "2026-08"
NAVY = "#14365C"

C_MK = {"low": "#2f855a", "mid": "#2b6cb0", "high": "#c05621"}
C_FS = {"neg": "#2b6cb0", "neu": "#718096", "high": "#dd6b20", "ext": "#7b341e"}


def market_range() -> pd.Series:
    """市场上 (high-low)/close 的横截面中位数，24h 平滑（与 regime_generator 口径一致：in_universe + quote_volume > 0 + low > 0）。"""
    lab = pd.read_parquet(LAB, columns=["symbol", "ts_end", "in_universe"])
    lab = lab[lab["in_universe"].fillna(False)]
    f = pd.read_parquet(FEAT, columns=["symbol", "ts_end", "high", "low", "close", "bar_missing", "quote_volume"])
    f = f[(~f.bar_missing.fillna(False)) & (f.quote_volume > 0) & (f.low > 0) & (f.close > 0) & (f.high >= f.low)]
    f = f.merge(lab[["symbol", "ts_end"]], on=["symbol", "ts_end"], how="inner")
    f["rng"] = (f.high - f.low) / f.close
    h = f.groupby("ts_end")["rng"].median().sort_index()
    return h.rolling(24, min_periods=12).mean()


def main() -> int:
    lab = pd.read_parquet(LAB, columns=["symbol", "ts_end", "funding_negative", "funding_neutral",
                                        "funding_high", "funding_extreme", "mkt_vol_state"])
    lab["month"] = lab.ts_end.dt.tz_localize(None).dt.to_period("M").astype(str)
    lab = lab[(lab.month >= START) & (lab.month <= END)]

    lab_mk = lab[lab["mkt_vol_state"].isin(["low", "mid", "high"])]
    mk = lab_mk.groupby(["month", "mkt_vol_state"]).size().unstack(fill_value=0)
    mk = mk.div(mk.sum(axis=1), axis=0) * 100
    mk = mk.reindex(columns=["low", "mid", "high"], fill_value=0)

    # funding rate：用原始结算记录，取「该小时之前最近一次结算」，避免 feature 列前向填充的陈旧值
    lab = lab.reset_index(drop=True)
    fa = pd.concat([pd.read_parquet(f) for f in glob.glob(
        str(ROOT / "data/01_layer2/funding/**/*.parquet"), recursive=True)], ignore_index=True)
    fa["t"] = fa.ts_funding.values.astype("datetime64[ns]")
    rate = np.full(len(lab), np.nan)
    ts = lab.ts_end.values.astype("datetime64[ns]")
    for sym, g in lab.groupby("symbol", sort=False):
        r = fa[fa.symbol == sym].sort_values("t")
        if r.empty:
            continue
        pos = np.searchsorted(r.t.values, ts[g.index.values], side="right") - 1
        rate[g.index.values] = np.where(
            pos >= 0, r.funding_rate.values[np.clip(pos, 0, len(r) - 1)], np.nan)
    m = lab.copy()
    m["fr"] = rate
    valid = m[m[["funding_negative", "funding_neutral", "funding_high"]].any(axis=1)]
    fs = valid.groupby("month").agg(
        neg=("funding_negative", "mean"), neu=("funding_neutral", "mean"),
        high=("funding_high", "mean"), ext=("funding_extreme", "mean")) * 100

    x = list(range(len(mk.index)))
    n = len(x)
    fig = plt.figure(figsize=(12.8, 7.4))
    gs = GridSpec(2, 2, height_ratios=[2.6, 1.25], width_ratios=[1, 1],
                  hspace=0.58, wspace=0.18, left=0.07, right=0.985, top=0.90, bottom=0.05)
    ax1, ax2 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])

    for k in ["low", "mid", "high"]:
        ax1.plot(x, mk[k], color=C_MK[k], lw=1.7)
    ax1.set_title("Market volatility state", loc="left", fontsize=10)
    ax1.set_ylabel("% of the month's labelled bars", fontsize=8)

    for k in ["neg", "neu", "high"]:
        ax2.plot(x, fs[k], color=C_FS[k], lw=1.7)
    ax2.plot(x, fs["ext"], color=C_FS["ext"], lw=1.4, ls="--")
    ax2.set_title("Funding state", loc="left", fontsize=10)

    for ax, series, colors in [
            (ax1, [("low", mk["low"]), ("mid", mk["mid"]), ("high", mk["high"])],
             {"low": C_MK["low"], "mid": C_MK["mid"], "high": C_MK["high"]}),
            (ax2, [("negative", fs["neg"]), ("neutral", fs["neu"]),
                   ("high", fs["high"]), ("extreme only", fs["ext"])],
             {"negative": C_FS["neg"], "neutral": C_FS["neu"], "high": C_FS["high"], "extreme only": C_FS["ext"]})]:
        for name, y in series:
            ax.annotate(name, (x[-1], float(y.iloc[-1])), xytext=(6, 0),
                        textcoords="offset points", va="center", fontsize=7,
                        color=colors[name], annotation_clip=False)

    for ax in (ax1, ax2):
        ax.set_ylim(0, 100)
        ax.set_xlim(-1, n + 12)
        ax.set_xticks(x[::6])
        ax.set_xticklabels(mk.index[::6], fontsize=7, rotation=30, ha="right")
        ax.tick_params(labelsize=7)
        ax.grid(axis="y", lw=0.3, alpha=0.35)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)

    # ---- 数值统计 ----
    rng = market_range()
    hours = lab.drop_duplicates("ts_end")[["ts_end", "mkt_vol_state"]].copy()
    hours["mkt"] = hours.ts_end.map(rng) * 100.0
    mk_stats = hours.groupby("mkt_vol_state")["mkt"].agg(["mean", "median", "min", "max"])

    rate = {k: m.loc[m[col].fillna(False), "fr"].dropna() * 1e4
            for k, col in [("neg", "funding_negative"), ("neu", "funding_neutral"),
                           ("high", "funding_high"), ("ext", "funding_extreme")]}

    rows = []
    for key, name, stat in [("low", "market  low", mk_stats.loc["low"]),
                            ("mid", "market  mid", mk_stats.loc["mid"]),
                            ("high", "market  high", mk_stats.loc["high"])]:
        rows.append([name, f"{mk[key].mean():.1f}%", f"{stat['mean']:.2f}", f"{stat['median']:.2f}",
                     f"{stat['min']:.2f}", f"{stat['max']:.2f}", "%"])
    for key, label, name in [("neg", "negative (≤p25)", "funding  negative"),
                             ("neu", "neutral (p25–p75)", "funding  neutral"),
                             ("high", "high (incl. extreme)", "funding  high (incl. ext.)"),
                             ("ext", "extreme only (>p90)", "funding  extreme only")]:
        s = rate[key]
        rows.append([name, f"{fs[key].mean():.1f}%", f"{s.mean():+.2f}", f"{s.median():+.2f}",
                     f"{s.min():+.2f}", f"{s.max():+.2f}", "bp"])

    axt = fig.add_subplot(gs[1, :])
    axt.axis("off")
    header = ["label", "share (mean)", "mean", "median", "min", "max", "unit"]
    tb = axt.table(cellText=rows, colLabels=header, loc="center", cellLoc="center",
                   colWidths=[0.26, 0.12, 0.11, 0.11, 0.11, 0.11, 0.07])
    tb.auto_set_font_size(False)
    tb.set_fontsize(7.4)
    tb.scale(1, 1.4)
    for (i, j), cell in tb.get_celld().items():
        cell.set_edgecolor("#e2e8f0")
        cell.set_linewidth(0.4)
        if i == 0:
            cell.set_facecolor(NAVY)
            cell.set_text_props(color="white", weight="bold")
        else:
            cell.set_facecolor("#f7fafc" if i % 2 else "white")
            if j == 0:
                cell.set_text_props(ha="left")

    fig.suptitle("Phase 2 · Monthly share of each label", fontsize=11, y=0.965)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=200, facecolor="white")
    plt.close(fig)

    print("months:", len(mk))
    for row in rows:
        print(row)
    print("saved", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
