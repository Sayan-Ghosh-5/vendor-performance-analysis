# Power BI Build Guide (3 pages)

**Page 1 — Executive Overview**
- KPI cards: Total Sales, Net Profit, Profit Margin %, Unsold Capital, Top 10 Spend Share %
- Line chart: monthly_sales[Sales] by Month
- Scatter: dim_vendor[Sales] × dim_vendor[Margin], size = Purchase Dollars (risk quadrant)
- Slicers: Month, VendorName

**Page 2 — Vendor Deep-Dive**
- Matrix: dim_vendor[VendorName, Score, OnTimeDelivery %, Avg Lead Time, Margin]
- Conditional formatting: Score < 70 red, 70–85 amber, >85 green
- Bar: Top 15 Purchase Dollars with CumulativeShare line (Pareto)
- Drillthrough filter on VendorNumber → vendor_brand_summary detail table

**Page 3 — Inventory & Cost Risk**
- Card: Unsold Capital; bar: unsold_inventory[CapitalLocked] by VendorNumber
- Column: bulk_bins[AvgUnitCost] by QtyBin (annotate % reduction)
- Box-style comparison: margin_tiers[ProfitMargin] by PerformanceTier

Relationships (single direction, *:1):
fact_sales[VendorNo]→dim_vendor, fact_purchases[VendorNumber]→dim_vendor,
fact_sales[Brand]→dim_brand, unsold_inventory[VendorNumber]→dim_vendor.
