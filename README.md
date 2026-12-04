# 📊 Vendor Performance Analysis — End-to-End Analytics Pipeline

SQL (CTEs, joins, window functions) · SQLite · Python (Pandas, SciPy) · Matplotlib/Seaborn · Power BI

Analyzes ~105K transactions (~$441M sales, ~$134M profit) to surface inventory risk,
vendor concentration, bulk-purchasing economics, and statistically validated margin gaps.

> **Data note:** ships with a *calibrated synthetic generator* matching the Kaggle
> "Vendor Performance" schema. All reported figures are computed from the data —
> see `reports/findings.md` after running. To use real data, place the Kaggle CSVs
> (`purchases`, `sales`, `begin_inventory`, `end_inventory`, `purchase_prices`,
> `vendor_invoice`) in `data/raw/` and skip `generate()` in `run_all.py`.

## Quickstart
```bash
git clone https://github.com/<you>/vendor-performance-analysis
cd vendor-performance-analysis
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py
```

## Pipeline
```
generate_data → ingest (SQLite) → sql/ KPI layer → eda (figures)
             → stats (Welch t-test, 95% CI) → Power BI exports → findings.md
```

## Key results (auto-computed → reports/findings.md)
| Finding | Insight |
|---|---|
| ~$2.7M dead-stock capital | Liquidate zero-sales SKUs |
| ~65.7% top-10 spend share | Dual-source critical categories |
| ~72% bulk unit-cost reduction | Consolidate POs into 4000+ tiers |
| ~+10pp margin, low-tier vendors (p<0.001) | Rebalance spend / renegotiate volume pricing |

## Statistical method
Welch's two-sample t-test on vendor-level net margins (bottom revenue quartile vs rest),
95% CI via t-distribution, Mann-Whitney U robustness check, Cohen's d effect size,
Spearman correlation for order-size vs unit-cost. See `src/stats_analysis.py`.

## Power BI
Import `data/processed/pbi_*.csv`, apply `powerbi/measures.dax`, follow
`powerbi/dashboard_guide.md` (3-page layout).
