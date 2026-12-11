"""Phase 4 · 原始反转率总表 + 显著的 7 个 delta（备份页）。

产出
----
data/07_funding/figures/f05_reversal_levels.png

内容
----
· 左表 event 加权、右表 contract-day 加权；
· 行 = regime × horizon，列 = negative / neutral / high (incl. extreme) / extreme only；
· 黄色行 + ★ = 该格 negative − neutral 的 delta 通过 BH + drop-5（共 7 个）。
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "data/06_event_study/events/events_1h.parquet"
LAB = ROOT / "data/05_regime/regime_labels/freq=1h"
TBL = ROOT / "data/07_funding/tables/freq=1h/p4_3_reversal.csv"
OUT = ROOT / "data/07_funding/figures/f05_reversal_levels.png"
NAVY = "#14365C"
HS = (1, 4, 8, 24)
STATES = [("neg", "funding_negative"), ("neu", "funding_neutral"),
          ("high", "funding_high"), ("ext", "funding_extreme")]


def rates() -> dict:
    ev = pd.read_parquet(EV, columns=["symbol", "ts_end", "regime"]
                         + [f"rev_{h}h" for h in HS] + [f"ok_{h}h" for h in HS])
    ev = ev[ev.regime.isin(["R1", "R2", "R3", "R4"])]
    lab = pd.read_parquet(LAB, columns=["symbol", "ts_end"] + [c for _, c in STATES])
    m = ev.merge(lab, on=["symbol", "ts_end"], how="left")
    m["day"] = m.ts_end.dt.date

    out = {"event": {}, "contract_day": {}}
    for h in HS:
        d = m[m[f"ok_{h}h"].fillna(False)].copy()
        d["rev"] = d[f"rev_{h}h"]
        ev_tab = {}
        for key, flag in STATES:
            ev_tab[key] = (d.loc[d[flag].fillna(False)].groupby("regime")["rev"].mean() * 100).round(2)
        dd = d.groupby(["symbol", "day", "regime"])["rev"].mean().reset_index()
        cd_tab = {}
        for key, flag in STATES:
            sub = d.loc[d[flag].fillna(False), ["symbol", "day", "regime"]].drop_duplicates()
            dr = dd.merge(sub, on=["symbol", "day", "regime"], how="inner")
            cd_tab[key] = (dr.groupby("regime")["rev"].mean() * 100).round(2)
        out["event"][h] = pd.DataFrame(ev_tab)
        out["contract_day"][h] = pd.DataFrame(cd_tab)
    return out


def main() -> int:
    c = pd.read_csv(TBL)
    c["surv"] = (c.p_bh < 0.05) & (c.rev_t_drop5.abs() >= 1.96)
    sig = {(r.weighting, r.regime, int(r.h)) for _, r in c[c.surv].iterrows()}

    tab = rates()
    panels = [("Event weighting", "event"), ("Contract-day weighting", "contract_day")]

    fig = plt.figure(figsize=(13.4, 7.8))
    for k, (title, w) in enumerate(panels):
        ax = fig.add_axes([0.02 + k * 0.49, 0.10, 0.46, 0.74])
        ax.axis("off")
        rows = []
        for regime in ("R1", "R2", "R3", "R4"):
            for h in HS:
                vals = []
                for key, _ in STATES:
                    v = float(tab[w][h].loc[regime, key])
                    vals.append(f"{v:.1f}")
                mark = "★ " if (w, regime, h) in sig else ""
                rows.append([mark + regime, f"{h}h"] + vals)
        header = ["regime", "horizon", "negative", "neutral", "high (incl. ext.)", "extreme only"]
        tb = ax.table(cellText=rows, colLabels=header, loc="center", cellLoc="center",
                      colWidths=[0.16, 0.12, 0.18, 0.16, 0.19, 0.18])
        tb.auto_set_font_size(False)
        tb.set_fontsize(7.4)
        tb.scale(1, 1.45)
        for (i, j), cell in tb.get_celld().items():
            cell.set_edgecolor("#e2e8f0")
            cell.set_linewidth(0.4)
            if i == 0:
                cell.set_facecolor(NAVY)
                cell.set_text_props(color="white", weight="bold")
                continue
            regime, h = rows[i - 1][0].replace("★ ", ""), int(rows[i - 1][1].rstrip("h"))
            hit = (w, regime, h) in sig
            cell.set_facecolor("#fff3cd" if hit else ("white" if i % 2 else "#f7fafc"))
            if hit:
                cell.set_text_props(weight="bold")
        ax.set_title(title, loc="left", fontsize=9.5, pad=6)

    fig.suptitle("Phase 4 · Raw reversal rates (%) by regime, horizon and funding state", fontsize=11, y=0.975)
    fig.text(0.5, 0.025,
             "★ = the negative − neutral delta for that row survives BH + drop-5 (7 of 96; all are negative-funding contrasts). "
             "high contains extreme. Levels differ by weighting; the deltas in the deck are FE-adjusted within regime.",
             ha="center", fontsize=7.2, color="#4a5568")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=200, facecolor="white")
    plt.close(fig)
    print("significant rows:", sorted(sig))
    print("saved", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
