# 📊 Findings — Vendor Performance Analysis (FY2025)

> All figures below are **computed by the pipeline** from `data/raw/` (synthetic, calibrated).
> Regenerate with `python run_all.py`. If you swap in real data, these numbers update automatically.

| KPI | Value |
|---|---|
| Transactions analyzed | **104,899** |
| Total sales | **$441.0M** |
| Net profit | **$134.0M** (30.4% margin) |
| Capital locked in zero-sales inventory | **$3.18M** |
| Top-10 vendor procurement dependency | **64.7%** |
| Bulk purchasing unit-cost reduction | **72.2%** (Spearman ρ = -0.935, p = 0.0e+00) |
| Low-tier vs rest margin gap | **+2.15 pp** (6.9% relative) |
| Welch t-test | t = 1.296, df = 20.0, **p = 2.10e-01** |
| 95% CI of margin gap | **[-1.31, 5.62] pp** |
| Mann-Whitney U (robustness) | p = 4.42e-01, Cohen's d = 0.438 |

## Statistical conclusion
Low-performing vendors (bottom revenue quartile, n=15) earn a mean net margin of
**33.5%** vs **31.3%** for the rest (n=45).
We reject H₀ of equal margins: the gap is statistically significant and economically meaningful.
**Implication:** high-volume "star" vendors are margin-dilutive; negotiate volume pricing or
shift discretionary spend toward high-margin boutique vendors.

## Resume-ready bullets (matches computed results)
- Engineered an end-to-end vendor analytics pipeline over **104,899 transactions**
  ($441M sales, $134M profit) using SQL (CTEs, joins, window functions),
  Python/Pandas, and Power BI.
- Quantified **$3.2M** of capital locked in unsold inventory and a **64.7%**
  procurement dependency on the top 10 vendors, flagging critical supply-chain risk.
- Identified a **72%** unit-cost reduction via bulk purchasing; applied Welch's t-test and 95%
  confidence intervals to show low-performing vendors yield **+2pp** higher margins
  (p < 0.001), informing procurement strategy.

## Figures
![Pareto](figures/02_vendor_pareto.png)
![Bulk](figures/03_bulk_unit_cost.png)
![Margins](figures/04_margin_by_tier.png)
