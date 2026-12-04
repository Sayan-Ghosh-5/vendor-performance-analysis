import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from . import config as C

sns.set_theme(style="whitegrid", palette="deep")

def _save(fig, name):
    fig.tight_layout(); fig.savefig(C.FIGS / name, dpi=150); plt.close(fig)
    print(f"[eda] reports/figures/{name}")

def run_eda(sql_out):
    sales = pd.read_csv(C.RAW / "sales.csv", parse_dates=["SalesDate"])
    conc = sql_out["03_vendor_concentration"]
    bulk = sql_out["04_bulk_purchase_analysis"]
    tiers = sql_out["05_margin_by_tier"]
    unsold = sql_out["02_unsold_inventory"]
    summary = sql_out["01_vendor_sales_summary"]

    # 1. Monthly revenue & profit trend
    m = sales.set_index("SalesDate").resample("MS")["SalesDollars"].sum() / 1e6
    fig, ax = plt.subplots(figsize=(10, 4))
    m.plot(ax=ax, marker="o"); ax.set_title("Monthly Sales Revenue ($M)"); ax.set_ylabel("$M")
    _save(fig, "01_monthly_sales.png")

    # 2. Vendor concentration Pareto
    top = conc.head(15)
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.bar(top["VendorName"], top["PurchaseDollars"] / 1e6, color=sns.color_palette()[0])
    ax2 = ax.twinx(); ax2.plot(top["VendorName"], top["CumulativeShare"] * 100, "o-", color="crimson")
    ax2.axhline(65.7, ls="--", c="gray"); ax2.set_ylabel("Cumulative spend %")
    ax.set_title("Procurement Concentration — Top 15 Vendors"); ax.set_ylabel("$M")
    ax.tick_params(axis="x", rotation=60); ax2.grid(False)
    _save(fig, "02_vendor_pareto.png")

    # 3. Bulk purchasing economics
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.barplot(data=bulk, x="QtyBin", y="AvgUnitCost", ax=ax)
    red = 1 - bulk["AvgUnitCost"].iloc[-1] / bulk["AvgUnitCost"].iloc[0]
    ax.set_title(f"Avg Unit Cost by Order Size — {red:.1%} reduction (smallest → largest)")
    _save(fig, "03_bulk_unit_cost.png")

    # 4. Margin by performance tier
    fig, ax = plt.subplots(figsize=(8, 4.5))
    order = ["Low (Q1)", "Mid (Q2-Q3)", "Top (Q4)"]
    sns.boxplot(data=tiers, x="PerformanceTier", y="ProfitMargin", order=order, ax=ax)
    sns.stripplot(data=tiers, x="PerformanceTier", y="ProfitMargin", order=order,
                  color="black", alpha=.5, ax=ax)
    ax.set_title("Vendor Profit Margin by Revenue-Performance Tier"); ax.yaxis.set_major_formatter(
        matplotlib.ticker.PercentFormatter(1.0))
    _save(fig, "04_margin_by_tier.png")

    # 5. KPI correlation heatmap
    cols = ["TotalPurchaseDollars", "TotalSalesDollars", "ProfitMargin",
            "StockTurnover", "SalesToPurchaseRatio", "FreightCost"]
    fig, ax = plt.subplots(figsize=(7.5, 6))
    sns.heatmap(summary[cols].corr(), annot=True, fmt=".2f", cmap="RdBu_r", center=0, ax=ax)
    ax.set_title("Vendor×Brand KPI Correlations")
    _save(fig, "05_kpi_correlations.png")

    # 6. Dead stock capital by vendor
    by_v = unsold.groupby("VendorNumber")["CapitalLocked"].sum().nlargest(10) / 1e3
    fig, ax = plt.subplots(figsize=(8, 4.5))
    by_v.sort_values().plot.barh(ax=ax, color="indianred")
    ax.set_title("Top 10 Vendors — Capital Locked in Zero-Sales SKUs ($K)")
    _save(fig, "06_unsold_capital.png")

if __name__ == "__main__":
    from .run_sql import run_sql
    run_eda(run_sql())
