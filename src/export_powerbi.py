import sqlite3
import pandas as pd
from . import config as C

def export():
    conn = sqlite3.connect(C.DB)
    exports = {
        "fact_sales":   "SELECT * FROM sales",
        "fact_purchases": """SELECT p.*, v.LeadTimeDays,
            CASE WHEN julianday(p.ReceivingDate)-julianday(p.PODate) <= v.LeadTimeDays
                 THEN 1 ELSE 0 END AS OnTimeFlag
            FROM purchases p JOIN vendors v ON v.VendorNumber = p.VendorNumber""",
        "dim_vendor":   "SELECT * FROM vendor_scorecard",
        "dim_brand":    """SELECT pp.Brand, pp.Description, pp.Size, pp.Volume, pp.PurchasePrice AS ListPrice,
            bvm.VendorNumber,
            (SELECT SUM(Dollars)/SUM(Quantity) FROM purchases pu WHERE pu.Brand = pp.Brand) AS AvgUnitCost
            FROM purchase_prices pp JOIN brand_vendor_map bvm ON bvm.Brand = pp.Brand""",
        "vendor_brand_summary": "SELECT * FROM vendor_sales_summary",
        "unsold_inventory":     "SELECT * FROM unsold_inventory",
        "vendor_concentration": "SELECT * FROM vendor_concentration",
        "bulk_bins":            "SELECT * FROM bulk_purchase_analysis",
        "margin_tiers":         "SELECT * FROM margin_by_tier",
        "monthly_sales": """SELECT strftime('%Y-%m', SalesDate) AS Month,
            SUM(SalesDollars) AS Sales, SUM(ExciseTax) AS ExciseTax FROM sales GROUP BY 1""",
    }
    for name, query in exports.items():
        pd.read_sql(query, conn).to_csv(C.PROC / f"pbi_{name}.csv", index=False)
        print(f"[powerbi] data/processed/pbi_{name}.csv")
    conn.close()

if __name__ == "__main__":
    export()
