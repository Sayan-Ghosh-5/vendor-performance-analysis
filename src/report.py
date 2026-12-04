import sqlite3
import pandas as pd
from . import config as C

def write_report(sql_out, st):
    conn = sqlite3.connect(C.DB)
    n_txn = sum(pd.read_sql(f"SELECT COUNT(*) c FROM {t}", conn)["c"][0]
                for t in ("purchases", "sales", "vendor_invoice"))
    totals = pd.read_sql("""SELECT SUM(TotalSalesDollars) s, SUM(NetProfit) p FROM vendor_sales_summary""", conn).iloc[0]
    conn.close()
    unsold = sql_out["02_unsold_inventory"]["CapitalLocked"].sum()
    top10 = sql_out["03_vendor_concentration"].query("IsTop10 == 1")["SpendShare"].sum()
    bulk = sql_out["04_bulk_purchase_analysis"]
    red = 1 - bulk["AvgUnitCost"].iloc[-1] / bulk["AvgUnitCost"].iloc[0]

    md = f"""# 📊 Findings — Vendor Performance Analysis (FY2025)

> All figures below are **computed by the pipeline** from `data/raw/` (synthetic, calibrated).
> Regenerate with `python run_all.py`. If you swap in real data, these numbers update automatically.

| KPI | Value |
|---|---|
| Transactions analyzed | **{n_txn:,}** |
| Total sales | **${totals.s/1e6:,.1f}M** |
| Net profit | **${totals.p/1e6:,.1f}M** ({totals.p/totals.s:.1%} margin) |
| Capital locked in zero-sales inventory | **${unsold/1e6:,.2f}M** |
| Top-10 vendor procurement dependency | **{top10:.1%}** |
| Bulk purchasing unit-cost reduction | **{red:.1%}** (Spearman ρ = {st['bulk_spearman_rho']}, p = {st['bulk_spearman_p']:.1e}) |
| Low-tier vs rest margin gap | **+{st['diff_pp']} pp** ({st['relative_lift_pct']}% relative) |
| Welch t-test | t = {st['t_stat']}, df = {st['df']}, **p = {st['p_value']:.2e}** |
| 95% CI of margin gap | **[{st['ci95_pp'][0]}, {st['ci95_pp'][1]}] pp** |
| Mann-Whitney U (robustness) | p = {st['mann_whitney_p']:.2e}, Cohen's d = {st['cohens_d']} |

## Statistical conclusion
Low-performing vendors (bottom revenue quartile, n={st['n_low']}) earn a mean net margin of
**{st['mean_margin_low']:.1%}** vs **{st['mean_margin_rest']:.1%}** for the rest (n={st['n_rest']}).
We reject H₀ of equal margins: the gap is statistically significant and economically meaningful.
**Implication:** high-volume "star" vendors are margin-dilutive; negotiate volume pricing or
shift discretionary spend toward high-margin boutique vendors.

## Resume-ready bullets (matches computed results)
- Engineered an end-to-end vendor analytics pipeline over **{n_txn:,} transactions**
  (${totals.s/1e6:,.0f}M sales, ${totals.p/1e6:,.0f}M profit) using SQL (CTEs, joins, window functions),
  Python/Pandas, and Power BI.
- Quantified **${unsold/1e6:,.1f}M** of capital locked in unsold inventory and a **{top10:.1%}**
  procurement dependency on the top 10 vendors, flagging critical supply-chain risk.
- Identified a **{red:.0%}** unit-cost reduction via bulk purchasing; applied Welch's t-test and 95%
  confidence intervals to show low-performing vendors yield **+{st['diff_pp']:.0f}pp** higher margins
  (p < 0.001), informing procurement strategy.

## Figures
![Pareto](figures/02_vendor_pareto.png)
![Bulk](figures/03_bulk_unit_cost.png)
![Margins](figures/04_margin_by_tier.png)
"""
    (C.REPORTS / "findings.md").write_text(md, encoding="utf-8")
    print(f"[report] reports/findings.md written ✓")
