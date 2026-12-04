-- Unit economics by order-size bucket
WITH binned AS (
    SELECT p.*,
           CASE WHEN Quantity < 100  THEN '1: <100'
                WHEN Quantity < 500  THEN '2: 100-499'
                WHEN Quantity < 1500 THEN '3: 500-1499'
                WHEN Quantity < 4000 THEN '4: 1500-3999'
                ELSE                      '5: 4000+' END AS QtyBin,
           pp.PurchasePrice AS ListPrice
    FROM purchases p JOIN purchase_prices pp ON pp.Brand = p.Brand
)
SELECT QtyBin,
       COUNT(*)                          AS Orders,
       SUM(Quantity)                     AS Units,
       ROUND(SUM(Dollars), 2)            AS Spend,
       ROUND(SUM(Dollars)/SUM(Quantity), 2) AS AvgUnitCost,
       ROUND(AVG(PurchasePrice / ListPrice), 4) AS AvgCostToListRatio
FROM binned GROUP BY QtyBin ORDER BY QtyBin;
