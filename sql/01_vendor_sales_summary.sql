-- Vendor × Brand P&L: CTEs + multi-table joins
WITH purchase_agg AS (
    SELECT VendorNumber, VendorName, Brand,
           SUM(Quantity)  AS TotalPurchaseQuantity,
           SUM(Dollars)   AS TotalPurchaseDollars
    FROM purchases
    GROUP BY VendorNumber, VendorName, Brand
),
sales_agg AS (
    SELECT VendorNo, Brand,
           SUM(SalesQuantity) AS TotalSalesQuantity,
           SUM(SalesDollars)  AS TotalSalesDollars,
           SUM(ExciseTax)     AS TotalExciseTax
    FROM sales
    GROUP BY VendorNo, Brand
),
freight AS (
    SELECT VendorNumber, SUM(Freight) AS FreightCost
    FROM vendor_invoice GROUP BY VendorNumber
)
SELECT p.VendorNumber, p.VendorName, p.Brand,
       pp.Description, pp.PurchasePrice AS ListPrice,
       p.TotalPurchaseQuantity, p.TotalPurchaseDollars,
       ROUND(p.TotalPurchaseDollars / NULLIF(p.TotalPurchaseQuantity,0), 2) AS AvgUnitCost,
       s.TotalSalesQuantity, s.TotalSalesDollars, s.TotalExciseTax,
       f.FreightCost,
       ROUND(s.TotalSalesDollars
             - (p.TotalPurchaseDollars / NULLIF(p.TotalPurchaseQuantity,0)) * s.TotalSalesQuantity, 2) AS GrossProfit,
       ROUND(s.TotalSalesDollars
             - (p.TotalPurchaseDollars / NULLIF(p.TotalPurchaseQuantity,0)) * s.TotalSalesQuantity
             - s.TotalExciseTax, 2) AS NetProfit,
       ROUND((s.TotalSalesDollars
             - (p.TotalPurchaseDollars / NULLIF(p.TotalPurchaseQuantity,0)) * s.TotalSalesQuantity
             - s.TotalExciseTax) / NULLIF(s.TotalSalesDollars,0), 4) AS ProfitMargin,
       ROUND(1.0 * s.TotalSalesQuantity / NULLIF(p.TotalPurchaseQuantity,0), 3) AS StockTurnover,
       ROUND(s.TotalSalesDollars / NULLIF(p.TotalPurchaseDollars,0), 3)         AS SalesToPurchaseRatio
FROM purchase_agg p
JOIN sales_agg s        ON s.VendorNo = p.VendorNumber AND s.Brand = p.Brand
JOIN purchase_prices pp ON pp.Brand = p.Brand
LEFT JOIN freight f     ON f.VendorNumber = p.VendorNumber;
