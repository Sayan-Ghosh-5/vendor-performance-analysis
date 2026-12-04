-- Procurement dependency: spend share + cumulative Pareto (window functions)
WITH vendor_spend AS (
    SELECT VendorNumber, VendorName,
           SUM(Dollars) AS PurchaseDollars,
           COUNT(*)     AS PurchaseOrders
    FROM purchases GROUP BY VendorNumber, VendorName
),
ranked AS (
    SELECT *,
           RANK() OVER (ORDER BY PurchaseDollars DESC) AS SpendRank,
           ROUND(PurchaseDollars / SUM(PurchaseDollars) OVER (), 4) AS SpendShare,
           ROUND(SUM(PurchaseDollars) OVER (ORDER BY PurchaseDollars DESC
                 ROWS UNBOUNDED PRECEDING) / SUM(PurchaseDollars) OVER (), 4) AS CumulativeShare
    FROM vendor_spend
)
SELECT *, CASE WHEN SpendRank <= 10 THEN 1 ELSE 0 END AS IsTop10 FROM ranked;
