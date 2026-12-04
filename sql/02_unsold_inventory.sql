-- Capital locked in SKUs with ZERO sales in the period
WITH sold_brands AS (SELECT DISTINCT Brand FROM sales),
dead_stock AS (
    SELECT e.InventoryId, e.City, e.Brand, e.Description, e.Size,
           e.onHand, e.Price,
           ROUND(e.onHand * e.Price, 2) AS CapitalLocked
    FROM end_inventory e
    LEFT JOIN sold_brands sb ON sb.Brand = e.Brand
    WHERE sb.Brand IS NULL AND e.onHand > 0
)
SELECT d.*, bvm.VendorNumber
FROM dead_stock d
LEFT JOIN brand_vendor_map bvm ON bvm.Brand = d.Brand
ORDER BY CapitalLocked DESC;
