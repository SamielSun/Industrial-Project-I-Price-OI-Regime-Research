# Phase 5 -- results (D4)

**判定：Phase 5 未通过。**

> **in-sample 声明**：本设计在看过全样本结果之后写定（GUIDANCE.md §8）。
> 下列所有数字都是 in-sample，**不构成盲测样本外结论**。回测覆盖全样本，不留切分。

---

## 0. 结论

- **A1**（primary）：净 Sharpe **-0.63**（95% CI [-1.34, 0.16]），毛 Sharpe 0.67，每笔毛边际 10.27bp vs 20bp 成本，t = -1.34 → **未通过**。
- **B1**（reference）：净 Sharpe **-1.41**（95% CI [-2.10, -0.63]），毛 Sharpe 1.38，每笔毛边际 9.32bp vs 20bp 成本，t = -2.99 → 参照臂，不设失败线。

失败判据（GUIDANCE.md §10）：只有主臂设失败线，净 Sharpe < 0.5 或 |t| < 1.5。

---

## 1. 主结果（表 1）

全样本 2022-03 .. 2026-08（54 个月）。cost* = 每笔毛边际（bp，分母为名义本金）；成本固定 20bp 往返。

| arm | variant | n_trades | skip_overlap | skip_cap | price_bp | fund_bp | cost_bp | net_bp | cost_star_bp | gross_sharpe | net_sharpe | ci_lo | ci_hi | ann_ret | ann_vol | mdd |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | base | 20551 | 7848 | 0 | 8.71 | 1.56 | 20.00 | -9.73 | 10.27 | 0.67 | -0.63 | -1.34 | 0.16 | -0.09 | 0.14 | -0.47 |
| B1 | base | 36055 | 0 | 0 | 9.38 | -0.06 | 20.00 | -10.68 | 9.32 | 1.38 | -1.41 | -2.10 | -0.63 | -0.16 | 0.12 | -0.54 |

## 2. baseline 对比（表 2）

同一全样本、同方向、同持有期、同 universe。

| arm | n_trades | cost_star_bp | gross_sharpe | net_sharpe | ci_lo | ci_hi |
|---|---:|---:|---:|---:|---:|---:|
| A1 (this arm) | 20551 | 10.27 | 0.67 | -0.63 | -1.34 | 0.16 |
| B1 (this arm) | 36055 | 9.32 | 1.38 | -1.41 | -2.10 | -0.63 |
| A1:price_alone | 129374 | 2.37 | 0.54 | -1.72 | -2.57 | -0.82 |
| A1:price_oi | 78992 | 2.77 | 0.43 | -1.58 | -2.44 | -0.66 |
| A1:oi_alone | 113125 | -2.38 | 0.31 | -2.05 | -2.95 | -1.11 |
| A1:funding_alone | 65643 | 3.78 | 0.31 | -1.50 | -2.28 | -0.70 |
| A1:random | 24682 | -8.30 | -0.82 | -2.99 | -3.83 | -2.17 |
| B1:price_alone | 277215 | -2.56 | 0.70 | -6.73 | -7.62 | -5.98 |
| B1:price_oi | 130349 | 0.42 | 0.53 | -5.44 | -6.38 | -4.70 |
| B1:oi_alone | 255683 | -1.58 | 0.49 | -8.39 | -9.79 | -7.34 |
| B1:funding_alone | 200815 | -0.70 | 0.54 | -6.51 | -7.98 | -5.50 |
| B1:random | 35284 | -0.59 | -0.04 | -7.96 | -9.27 | -6.87 |
| buy_and_hold |  |  | -0.21 | -0.22 | -1.08 | 0.74 |

---

## 3. by-regime / by-asset（表 3）

| arm | dim | key | n | price_bp | fund_bp | net_bp |
|---|---|---|---:|---:|---:|---:|
| A1 | cell | 4 | 20551 | 8.71 | 1.56 | -9.73 |
| A1 | state | 0 | 20551 | 8.71 | 1.56 | -9.73 |
| A1 | mkt_vol | high | 8759 | 19.25 | 1.24 | 0.49 |
| A1 | mkt_vol | low | 5263 | 4.65 | 2.40 | -12.95 |
| A1 | mkt_vol | mid | 6341 | -4.99 | 1.37 | -23.62 |
| A1 | mkt_vol | unknown | 188 | 72.05 | 0.60 | 52.65 |
| B1 | cell | 4 | 36055 | 9.38 | -0.06 | -10.68 |
| B1 | state | 0 | 13003 | 17.11 | 0.18 | -2.71 |
| B1 | state | 1 | 14384 | 4.54 | -0.06 | -15.52 |
| B1 | state | 2 | 3123 | 2.08 | -0.23 | -18.16 |
| B1 | state | 3 | 5545 | 8.65 | -0.50 | -11.86 |
| B1 | mkt_vol | high | 36055 | 9.38 | -0.06 | -10.68 |

按合约（每臂 net_bp 最差 8 个与最好 8 个）：

| arm | bucket | sym | n | net_bp |
|---|---|---|---:|---:|
| A1 | worst | LUNAUSDT | 11 | -1927.79 |
| A1 | worst | PLAYUSDT | 11 | -446.53 |
| A1 | worst | REEFUSDT | 17 | -402.20 |
| A1 | worst | IPUSDT | 21 | -232.67 |
| A1 | worst | EIGENUSDT | 56 | -178.92 |
| A1 | worst | ALICEUSDT | 36 | -164.11 |
| A1 | worst | HIGHUSDT | 48 | -154.21 |
| A1 | worst | GOATUSDT | 22 | -128.80 |
| A1 | best | BLURUSDT | 44 | 122.04 |
| A1 | best | BLZUSDT | 32 | 130.17 |
| A1 | best | RSRUSDT | 10 | 135.01 |
| A1 | best | MINAUSDT | 17 | 138.89 |
| A1 | best | SKYAIUSDT | 31 | 142.09 |
| A1 | best | LABUSDT | 16 | 145.79 |
| A1 | best | BONDUSDT | 10 | 171.69 |
| A1 | best | ESPORTSUSDT | 11 | 1087.26 |
| B1 | worst | LUNAUSDT | 10 | -563.94 |
| B1 | worst | SIRENUSDT | 12 | -386.00 |
| B1 | worst | RIVERUSDT | 14 | -360.26 |
| B1 | worst | AI16ZUSDT | 10 | -150.10 |
| B1 | worst | HNTUSDT | 20 | -135.90 |
| B1 | worst | LABUSDT | 12 | -113.17 |
| B1 | worst | SKYAIUSDT | 33 | -105.60 |
| B1 | worst | STRKUSDT | 11 | -104.85 |
| B1 | best | ROSEUSDT | 16 | 57.78 |
| B1 | best | MOODENGUSDT | 22 | 62.79 |
| B1 | best | FLMUSDT | 14 | 64.44 |
| B1 | best | CKBUSDT | 33 | 74.55 |
| B1 | best | PLAYUSDT | 20 | 76.46 |
| B1 | best | CELRUSDT | 40 | 78.84 |
| B1 | best | FRONTUSDT | 10 | 88.74 |
| B1 | best | SPXUSDT | 20 | 133.05 |

---

## 4. 价格 / funding / 成本拆分（表 4）

| arm | price_bp | fund_bp | cost_bp | net_bp | cost_star_bp | n_settle | n_settle_missing |
|---|---:|---:|---:|---:|---:|---:|---:|
| A1 | 8.71 | 1.56 | 20.00 | -9.73 | 10.27 | 25590 | 14 |
| B1 | 9.38 | -0.06 | 20.00 | -10.68 | 9.32 | 5614 | 1 |

**LUNA 敏感性不做。** LUNA 崩盘（2022-05）在全样本内，A1 的格子里 0 笔、B1 的格子里 1 笔，
剔除后数值不变 —— 这个敏感性在结构上不可能提供信息，因此不报。

---

## 5. 闸门与跳过计数

| arm | src | cell | cut | h | n | level | q | yraw | n_pos | last12 | role |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| B1 | P3 | R4 | high | 1 | 36055 | 10.06 | 0.02 | 1.02 | 5 | 0.27 | reference (no funding condition) |
| A1 | P4 | R4 | neg | 8 | 28399 | 17.82 | 0.01 | 2.94 | 4 | 2.57 | primary (note hypothesis) |

| arm | n_events | n_trades | skip_gap | skip_overlap | skip_cap |
|---|---:|---:|---:|---:|---:|
| A1 | 28399 | 20551 | 0 | 7848 | 0 |
| B1 | 36055 | 36055 | 0 | 0 | 0 |

---

## 6. 归因

- **A1**：毛边际 10.27bp - 成本 20bp = -9.73bp/笔；盈亏平衡成本 10.27bp，距现实 taker 20bp 差 -9.73bp。
- **B1**：毛边际 9.32bp - 成本 20bp = -10.68bp/笔；盈亏平衡成本 9.32bp，距现实 taker 20bp 差 -10.68bp。

A1：价格 8.71bp + funding 1.56bp = 毛 10.27bp，仍低于 20bp 成本。
B1：价格 9.38bp，funding -0.06bp，毛 9.32bp —— 离成本还差 10.68bp。

---

## 7. 图表

![f01 累计净值与回撤](../data/08_strategy/figures/f01_equity.png)

f01 累计净值（实线 = 净，虚线 = 毛）与回撤。全样本 2022-03..2026-08，两条臂。

![f02 cost* 对 20bp 成本线](../data/08_strategy/figures/f02_cost_hurdle.png)

f02 每笔毛边际（cost*）对 20bp taker 往返；两条臂都没到线，最好的是 A1（10.27bp，差 9.73bp）。

![f03 逐年毛边际（cost*）](../data/08_strategy/figures/f03_year_decay.png)

f03 逐年毛边际（全样本），虚线是 20bp 成本。越过线的组合：A1 2023。

---

## 8. 复现

    python -m phase5_simple_strategy.build all

产物：data/08_strategy/tables/p5_*.csv 与本文件。
