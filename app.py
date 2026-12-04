import json
import sqlite3
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Vendor Performance Dashboard", page_icon="📊", layout="wide")

ROOT = Path(__file__).resolve().parent
DB = ROOT / "db/vendor.db"
STATS_JSON = ROOT / "reports/stats_results.json"


@st.cache_data
def load_data():
    conn = sqlite3.connect(DB)
    data = {
        "summary": pd.read_sql("SELECT * FROM vendor_sales_summary", conn),
        "unsold": pd.read_sql("SELECT * FROM unsold_inventory", conn),
        "conc": pd.read_sql("SELECT * FROM vendor_concentration", conn),
        "bulk": pd.read_sql("SELECT * FROM bulk_purchase_analysis", conn),
        "tiers": pd.read_sql("SELECT * FROM margin_by_tier", conn),
        "scorecard": pd.read_sql("SELECT * FROM vendor_scorecard", conn),
        "monthly": pd.read_sql(
            "SELECT strftime('%Y-%m', SalesDate) AS Month, SUM(SalesDollars) AS Sales, SUM(ExciseTax) AS ExciseTax FROM sales GROUP BY 1 ORDER BY 1",
            conn,
        ),
    }
    conn.close()
    stats_res = json.loads(STATS_JSON.read_text()) if STATS_JSON.exists() else {}
    return data, stats_res


data, stats_res = load_data()
summary = data["summary"]
unsold = data["unsold"]
conc = data["conc"]
bulk = data["bulk"]
tiers = data["tiers"]
scorecard = data["scorecard"]
monthly = data["monthly"]

st.sidebar.title("📊 Navigation")
page = st.sidebar.radio(
    "Select Page",
    ["1. Executive Overview", "2. Vendor Deep-Dive", "3. Inventory & Cost Risk"],
)

if page == "1. Executive Overview":
    st.title("Executive Overview — FY2025 Vendor Performance")

    total_sales = summary["TotalSalesDollars"].sum()
    net_profit = summary["NetProfit"].sum()
    margin = net_profit / total_sales if total_sales else 0
    unsold_cap = unsold["CapitalLocked"].sum()
    top10_share = conc.loc[conc["IsTop10"] == 1, "SpendShare"].sum()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Sales", f"${total_sales/1e6:,.1f}M")
    c2.metric("Net Profit", f"${net_profit/1e6:,.1f}M")
    c3.metric("Net Margin", f"{margin:.1%}")
    c4.metric("Unsold Capital", f"${unsold_cap/1e6:,.2f}M")
    c5.metric("Top-10 Spend Share", f"{top10_share:.1%}")

    col1, col2 = st.columns(2)
    with col1:
        fig_m = px.line(
            monthly,
            x="Month",
            y="Sales",
            markers=True,
            title="Monthly Sales Revenue ($)",
        )
        fig_m.update_layout(yaxis_tickprefix="$", yaxis_tickformat=",.0f")
        st.plotly_chart(fig_m, use_container_width=True)

    with col2:
        fig_sc = px.scatter(
            scorecard,
            x="Sales",
            y="Margin",
            size="Score",
            color="OnTimeDeliveryRate",
            hover_name="VendorName",
            title="Vendor Risk Quadrant: Sales vs. Net Margin",
            color_continuous_scale="Viridis",
        )
        fig_sc.update_layout(yaxis_tickformat=".0%", xaxis_tickprefix="$")
        st.plotly_chart(fig_sc, use_container_width=True)

elif page == "2. Vendor Deep-Dive":
    st.title("Vendor Deep-Dive & Procurement Concentration")

    top15 = conc.head(15)
    fig_p = go.Figure()
    fig_p.add_trace(go.Bar(x=top15["VendorName"], y=top15["PurchaseDollars"] / 1e6, name="Spend ($M)"))
    fig_p.add_trace(
        go.Scatter(
            x=top15["VendorName"],
            y=top15["CumulativeShare"] * 100,
            name="Cumulative %",
            yaxis="y2",
            mode="lines+markers",
            line=dict(color="crimson"),
        )
    )
    fig_p.update_layout(
        title="Procurement Concentration — Top 15 Vendors",
        yaxis=dict(title="Purchase Spend ($M)"),
        yaxis2=dict(title="Cumulative Share (%)", overlaying="y", side="right", range=[0, 105]),
    )
    st.plotly_chart(fig_p, use_container_width=True)

    st.subheader("Vendor Scorecard")
    st.dataframe(
        scorecard[["VendorNumber", "VendorName", "Score", "OnTimeDeliveryRate", "AvgLeadTime", "Sales", "Margin"]]
        .style.format({"OnTimeDeliveryRate": "{:.1%}", "AvgLeadTime": "{:.1f}d", "Sales": "${:,.0f}", "Margin": "{:.1%}"}),
        use_container_width=True,
    )

    selected_vendor = st.selectbox("Inspect Vendor Brands", sorted(summary["VendorName"].unique()))
    v_df = summary[summary["VendorName"] == selected_vendor]
    st.dataframe(
        v_df[["Brand", "Description", "TotalSalesDollars", "NetProfit", "ProfitMargin", "StockTurnover"]],
        use_container_width=True,
    )

else:
    st.title("Inventory & Cost Risk")

    col1, col2 = st.columns(2)
    with col1:
        red = 1 - bulk["AvgUnitCost"].iloc[-1] / bulk["AvgUnitCost"].iloc[0]
        fig_b = px.bar(
            bulk,
            x="QtyBin",
            y="AvgUnitCost",
            text_auto=".2f",
            title=f"Bulk Purchasing: Avg Unit Cost ({red:.1%} reduction)",
        )
        st.plotly_chart(fig_b, use_container_width=True)

    with col2:
        fig_t = px.box(
            tiers,
            x="PerformanceTier",
            y="ProfitMargin",
            points="all",
            category_orders={"PerformanceTier": ["Low (Q1)", "Mid (Q2-Q3)", "Top (Q4)"]},
            title="Net Margin by Revenue-Performance Tier",
        )
        fig_t.update_layout(yaxis_tickformat=".0%")
        st.plotly_chart(fig_t, use_container_width=True)

    if stats_res:
        st.info(
            f"**Welch's t-test**: Low-tier (Q1) mean margin **{stats_res['mean_margin_low']:.1%}** vs. "
            f"rest **{stats_res['mean_margin_rest']:.1%}** "
            f"(**+{stats_res['diff_pp']} pp**, 95% CI {stats_res['ci95_pp']}, p = {stats_res['p_value']:.2e})"
        )

    st.subheader("Top 10 Vendors by Capital Locked in Zero-Sales SKUs")
    by_v = unsold.groupby("VendorNumber", as_index=False)["CapitalLocked"].sum().nlargest(10, "CapitalLocked")
    fig_u = px.bar(by_v, x="CapitalLocked", y=by_v["VendorNumber"].astype(str), orientation="h", title="Dead Stock Capital ($)")
    st.plotly_chart(fig_u, use_container_width=True)
