"""Phase 4 · 资金费五路拆分（1h）的均值收益表（备份页）。

产出
----
data/07_funding/figures/f06_disjoint_states.png

口径
----
· 数据：p4_7_disjoint.csv，h=1，event 与 contract-day 两个加权并排。
· 行 = negative / neutral / high_only / extreme / degenerate / high（合并）。
· 列 = R1..R4；值 = y_raw 均值（bp）。
· degenerate = 该合约 p75 与 p90 相等的行；格子薄（217–316 个合约-月），只作描述。
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TBL = ROOT / "data/07_funding/tables/freq=1h/p4_7_disjoint.csv"
OUT = ROOT / "data/07_funding/figures/f06_disjoint_states.png"
NAVY = "#14365C"

ROWS = [("negative", "negative"), ("neutral", "neutral"), ("high_only", "high only"),
        ("extreme", "extreme"), ("degenerate", "degenerate"), ("high", "high (union)")]
COLS = ["R1", "R2", "R3", "R4"]


def main() -> int:
    d = pd.read_csv(TBL)
    d = d[(d.h == 1) & d.regime.isin(COLS)]
    fig = plt.figure(figsize=(12.4, 4.6))
    for k, (w, title) in enumerate([("event", "Event weighting"), ("contract_day", "Contract-day weighting")]):
        sub = d[d.weighting == w].set_index(["funding", "regime"])
        rows = []
        for key, label in ROWS:
            vals = []
            for c in COLS:
                v = sub.loc[(key, c), "y_raw_mean_bp"] if (key, c) in sub.index else float("nan")
                vals.append(f"{v:+.2f}")
            rows.append([label] + vals)
        ax = fig.add_axes([0.04 + k * 0.49, 0.16, 0.44, 0.62])
        ax.axis("off")
        tb = ax.table(cellText=rows, colLabels=["funding", "R1", "R2", "R3", "R4"],
                      loc="center", cellLoc="center")
        tb.auto_set_font_size(False)
        tb.set_fontsize(8.2)
        tb.scale(1, 1.55)
        for (i, j), cell in tb.get_celld().items():
            cell.set_edgecolor("#e2e8f0")
            cell.set_linewidth(0.4)
            if i == 0:
                cell.set_facecolor(NAVY)
                cell.set_text_props(color="white", weight="bold")
            else:
                label = rows[i - 1][0]
                cell.set_facecolor("#fff3cd" if label == "degenerate" else ("#f7fafc" if i % 2 else "white"))
        ax.set_title(title, loc="left", fontsize=9.5, pad=4)

    fig.suptitle("Phase 4 · Five-way funding split at 1h: mean market-neutral return (bp)", fontsize=11, y=0.955)
    fig.text(0.5, 0.025,
             "high (union) is the weighted combination of high only and extreme. degenerate = rows where p75 = p90; "
             "the degenerate cell has only 217-316 contract-months, so read it as descriptive. No test is attached to this table.",
             ha="center", fontsize=7, color="#4a5568")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=200, facecolor="white")
    plt.close(fig)
    print("saved", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
