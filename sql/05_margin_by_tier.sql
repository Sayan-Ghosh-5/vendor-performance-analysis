-- Performance tiers by revenue contribution (NTILE) → vendor-level margins
WITH vendor_perf AS (
    SELECT VendorNumber, VendorName,
           SUM(TotalSalesDollars) AS SalesDollars,
           SUM(NetProfit)         AS NetProfit,
           SUM(NetProfit) / NULLIF(SUM(TotalSalesDollars), 0) AS ProfitMargin
    FROM vendor_sales_summary GROUP BY VendorNumber, VendorName
),
tiered AS (
    SELECT *, NTILE(4) OVER (ORDER BY SalesDollars ASC) AS Quartile FROM vendor_perf
)
SELECT *, CASE Quartile WHEN 1 THEN 'Low (Q1)' WHEN 4 THEN 'Top (Q4)'
                        ELSE 'Mid (Q2-Q3)' END AS PerformanceTier
FROM tiered;
