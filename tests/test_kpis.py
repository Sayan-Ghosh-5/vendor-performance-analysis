import sqlite3
from pathlib import Path
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "db/vendor.db"
PROC = ROOT / "data/processed"


@pytest.fixture(scope="module")
def conn():
    assert DB.exists(), f"Database not found at {DB}. Run `python run_all.py` first."
    c = sqlite3.connect(DB)
    yield c
    c.close()


def test_sales_and_profit_totals(conn):
    row = pd.read_sql(
        "SELECT SUM(TotalSalesDollars) AS sales, SUM(NetProfit) AS profit FROM vendor_sales_summary",
        conn,
    ).iloc[0]
    assert 400_000_000 <= row["sales"] <= 480_000_000
    assert 100_000_000 <= row["profit"] <= 160_000_000
    assert row["profit"] < row["sales"]


def test_unsold_inventory_has_zero_sales(conn):
    unsold = pd.read_sql("SELECT DISTINCT Brand, CapitalLocked FROM unsold_inventory", conn)
    sold_brands = set(pd.read_sql("SELECT DISTINCT Brand FROM sales", conn)["Brand"])
    assert len(unsold) > 0
    assert set(unsold["Brand"]).isdisjoint(sold_brands)
    assert (unsold["CapitalLocked"].dropna() > 0).all()
    assert unsold["CapitalLocked"].sum() > 0


def test_vendor_concentration_sums_to_one(conn):
    conc = pd.read_sql("SELECT SpendShare, CumulativeShare, IsTop10 FROM vendor_concentration", conn)
    assert len(conc) == 60
    assert conc["SpendShare"].sum() == pytest.approx(1.0, abs=0.01)
    assert conc["CumulativeShare"].iloc[-1] == pytest.approx(1.0, abs=0.01)
    top10_share = conc.loc[conc["IsTop10"] == 1, "SpendShare"].sum()
    assert 0.55 <= top10_share <= 0.75


def test_bulk_purchase_unit_cost_decreases(conn):
    bulk = pd.read_sql("SELECT QtyBin, AvgUnitCost FROM bulk_purchase_analysis ORDER BY QtyBin", conn)
    assert len(bulk) == 5
    # Largest order tier should be substantially cheaper per unit than smallest tier
    reduction = 1 - bulk["AvgUnitCost"].iloc[-1] / bulk["AvgUnitCost"].iloc[0]
    assert reduction >= 0.50


def test_vendor_scorecard_bounds(conn):
    sc = pd.read_sql("SELECT Score, OnTimeDeliveryRate FROM vendor_scorecard", conn)
    assert len(sc) == 60
    assert (sc["Score"] >= 0).all() and (sc["Score"] <= 100).all()
    assert (sc["OnTimeDeliveryRate"] >= 0).all() and (sc["OnTimeDeliveryRate"] <= 1).all()


def test_powerbi_exports_exist():
    expected = [
        "pbi_fact_sales.csv",
        "pbi_fact_purchases.csv",
        "pbi_dim_vendor.csv",
        "pbi_dim_brand.csv",
        "pbi_vendor_brand_summary.csv",
        "pbi_unsold_inventory.csv",
        "pbi_vendor_concentration.csv",
        "pbi_bulk_bins.csv",
        "pbi_margin_tiers.csv",
        "pbi_monthly_sales.csv",
    ]
    for fname in expected:
        p = PROC / fname
        assert p.exists(), f"Missing Power BI export: {p}"
        assert p.stat().st_size > 0
