-- Composite scorecard: delivery reliability + profitability + freight efficiency
WITH delivery AS (
    SELECT p.VendorNumber,
           AVG(julianday(p.ReceivingDate) - julianday(p.PODate)) AS AvgLeadTime,
           AVG(CASE WHEN julianday(p.ReceivingDate) - julianday(p.PODate) <= v.LeadTimeDays
                    THEN 1.0 ELSE 0.0 END) AS OnTimeDeliveryRate
    FROM purchases p JOIN vendors v ON v.VendorNumber = p.VendorNumber
    GROUP BY p.VendorNumber
),
econ AS (
    SELECT VendorNumber, SUM(TotalSalesDollars) AS Sales,
           SUM(NetProfit)/NULLIF(SUM(TotalSalesDollars),0) AS Margin,
           MAX(FreightCost) AS Freight
    FROM vendor_sales_summary GROUP BY VendorNumber
),
joined AS (
    SELECT d.VendorNumber, v.VendorName, d.AvgLeadTime, d.OnTimeDeliveryRate,
           e.Sales, e.Margin, e.Freight,
           e.Freight / NULLIF(e.Sales,0) AS FreightRatio
    FROM delivery d JOIN econ e ON e.VendorNumber = d.VendorNumber
    JOIN vendors v ON v.VendorNumber = d.VendorNumber
)
SELECT *,
       ROUND(100 * (0.40 * OnTimeDeliveryRate
             + 0.35 * (Margin - MIN(Margin) OVER ()) / NULLIF(MAX(Margin) OVER () - MIN(Margin) OVER (),0)
             + 0.25 * (1 - (FreightRatio - MIN(FreightRatio) OVER ())
                       / NULLIF(MAX(FreightRatio) OVER () - MIN(FreightRatio) OVER (),0))), 1) AS Score
FROM joined ORDER BY Score DESC;
