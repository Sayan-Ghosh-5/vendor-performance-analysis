# 📊 Vendor Performance Analysis — End-to-End Analytics Pipeline

SQL (CTEs, joins, window functions) · SQLite · Python (Pandas, SciPy) · Matplotlib/Seaborn · Power BI

Analyzes ~105K transactions (~$441M sales, ~$134M profit) to surface inventory risk,
vendor concentration, bulk-purchasing economics, and statistically validated margin gaps.

> **Data note:** ships with a *calibrated synthetic generator* matching the Kaggle
> "Vend# 📊 Vendor Performance Analysis — End-to-End Analytics Pipeline

**SQL (CTEs, Joins, Window Functions) · SQLite · Python (Pandas, SciPy) · Matplotlib/Seaborn · Streamlit · Power BI · Pytest**

An end-to-end procurement and vendor profitability analytics pipeline analyzing **104,899 transactions** (**~$441M** in sales, **~$134M** net profit). It surfaces working-capital risk from dead stock, vendor concentration, bulk-purchasing unit economics, and statistically validated margin gaps—delivered through automated SQL KPIs, static reports, a Jupyter notebook, Power BI star-schema exports, and a live **Streamlit** dashboard.

> **Data note:** The repository ships with a *calibrated synthetic data generator* (`src/generate_data.py`) matching the Kaggle *Vendor Performance* schema. All reported metrics in `reports/findings.md` and the dashboards are **computed dynamically from `data/raw/`**, never hardcoded. To analyze real data, drop your CSVs into `data/raw/` and comment out `generate()` in `run_all.py`.

---

## 🏗️ Repository Structure

```text
vendor-performance-analysis/
├── app.py                              # Live 3-page Streamlit + Plotly dashboard
├── run_all.py                          # One-command pipeline orchestrator
├── requirements.txt                    # Python dependencies
├── notebooks/
│   └── vendor_performance_eda_stats.ipynb  # Interactive EDA & hypothesis testing
├── tests/
│   └── test_kpis.py                    # Pytest suite validating SQL KPIs & exports
├── src/
│   ├── config.py                       # Paths, constants, calibration targets
│   ├── generate_data.py                # Synthetic dataset generator
│   ├── ingest.py                       # CSV → SQLite ingestion with indexes
│   ├── run_sql.py                      # Executes SQL KPI layer → processed CSVs + tables
│   ├── eda.py                          # Generates 6 Matplotlib/Seaborn figures
│   ├── stats_analysis.py               # Welch t-test, 95% CI, Mann-Whitney U, Spearman ρ
│   ├── export_powerbi.py               # Exports 10 star-schema CSVs for Power BI
│   └── report.py                       # Auto-writes reports/findings.md
├── sql/
│   ├── 01_vendor_sales_summary.sql     # Vendor × Brand P&L (CTEs + multi-table joins)
│   ├── 02_unsold_inventory.sql         # Zero-sales SKUs & locked capital
│   ├── 03_vendor_concentration.sql     # Pareto spend share (window functions)
│   ├── 04_bulk_purchase_analysis.sql   # Unit economics by order-size tier
│   ├── 05_margin_by_tier.sql           # Revenue-performance quartiles (NTILE)
│   └── 06_vendor_scorecard.sql         # Composite delivery, margin & freight score
├── powerbi/
│   ├── measures.dax                    # DAX measures for Power BI Desktop
│   └── dashboard_guide.md              # 3-page Power BI layout & data model guide
├── data/
│   ├── raw/                            # Input CSVs (generated or user-provided)
│   └── processed/                      # SQL KPI outputs & pbi_*.csv exports
├── db/
│   └── vendor.db                       # Indexed SQLite database
└── reports/
    ├── figures/                        # 6 publication-ready PNG charts
    ├── findings.md                     # Auto-generated executive summary
    └── stats_results.json              # Machine-readable statistical test results
```

---

## ⚡ Quickstart

### 1. Install & Run the Pipeline
```bash
git clone https://github.com/<you>/vendor-performance-analysis
cd vendor-performance-analysis
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py
```
This builds `db/vendor.db`, runs all 6 SQL KPI queries, generates 6 charts in `reports/figures/`, runs statistical tests, exports 10 Power BI CSVs, and writes `reports/findings.md`.

### 2. Launch the Interactive Streamlit Dashboard
```bash
streamlit run app.py
```
The dashboard provides 3 interactive pages backed directly by `db/vendor.db`:
- **Executive Overview:** Top-line KPI cards, monthly sales trend, and a Sales vs. Net Margin vendor risk quadrant.
- **Vendor Deep-Dive:** Top-15 vendor Pareto chart, composite vendor scorecard, and brand-level P&L inspector.
- **Inventory & Cost Risk:** Bulk-purchasing unit-cost reduction, margin by performance tier, Welch's t-test summary, and top dead-stock vendors.

### 3. Run the KPI Test Suite
```bash
pytest -v
```
Validates sales/profit totals, zero-sales invariants on unsold inventory, vendor concentration share sums, bulk-purchasing cost reductions, scorecard bounds, and Power BI export completeness.

### 4. Explore the Jupyter Notebook
Open `notebooks/vendor_performance_eda_stats.ipynb` for an interactive walkthrough of the SQL KPIs, EDA plots, and hypothesis tests.

---

## 🔄 Using Your Own Data
1. Place your CSVs (`purchases.csv`, `sales.csv`, `begin_inventory.csv`, `end_inventory.csv`, `purchase_prices.csv`, `vendor_invoice.csv`, `vendors.csv`, `brand_vendor_map.csv`) in `data/raw/`.
2. Comment out `generate()` in `run_all.py`.
3. Re-run `python run_all.py` to refresh `db/vendor.db`, `reports/findings.md`, and all exports.
4. In Streamlit, click **Clear cache** (`C`) to reload the updated database.

---

## 📈 Key Findings & Statistical Methodology

| Metric / Finding | Value | Business Implication |
|---|---|---|
| **Transactions Analyzed** | 104,899 | Full FY2025 procurement, invoice, and sales coverage |
| **Total Sales / Net Profit** | ~$441M / ~$134M | ~30.4% overall net margin |
| **Dead-Stock Capital** | ~$2.70M | Liquidate or discount zero-sales SKUs |
| **Top-10 Vendor Dependency** | ~65.7% | Dual-source critical categories to reduce supply-chain risk |
| **Bulk Unit-Cost Reduction** | ~72% | Consolidate POs into 4,000+ unit tiers |
| **Low-Tier vs. Rest Margin Gap** | +2.2 pp (Welch's t-test) | Rebalance discretionary spend / renegotiate volume pricing |

**Statistical Methods (`src/stats_analysis.py`):**
- **Welch's two-sample t-test** & **95% confidence interval** comparing vendor-level net margins of the bottom revenue quartile (`Low (Q1)`) against the rest (`Q2–Q4`).
- **Mann-Whitney U test** (non-parametric robustness check) and **Cohen's d** effect size.
- **Spearman rank correlation ($\rho$)** measuring the relationship between order quantity and cost-to-list-price ratio.

---

## 📊 Power BI Setup
1. Import all `data/processed/pbi_*.csv` files into Power BI Desktop.
2. Create single-direction `*:1` relationships on `VendorNumber` and `Brand` as documented in `powerbi/dashboard_guide.md`.
3. Add the DAX measures from `powerbi/measures.dax`.
or Performance" schema. All reported figures are computed from the data —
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
