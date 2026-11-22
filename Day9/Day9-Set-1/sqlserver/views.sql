/* Task 1: Two views and an updatable view with WITH CHECK OPTION */
USE Day9RetailFulfilment;
GO

/* Hides CostPrice and supplier details from the order-summary view. */
CREATE OR ALTER VIEW dbo.vw_order_summary
AS
SELECT
    o.OrderID,
    o.OrderDate,
    o.OrderStatus,
    c.CustomerName,
    p.ProductName,
    ol.Quantity,
    ol.UnitPrice,
    CAST(ol.Quantity * ol.UnitPrice AS DECIMAL(12,2)) AS LineTotal
FROM dbo.Orders AS o
INNER JOIN dbo.Customers AS c
    ON c.CustomerID = o.CustomerID
INNER JOIN dbo.OrderLines AS ol
    ON ol.OrderID = o.OrderID
INNER JOIN dbo.Products AS p
    ON p.ProductID = ol.ProductID;
GO

/* Products at or below their reorder level. */
CREATE OR ALTER VIEW dbo.vw_low_stock
AS
SELECT
    ProductID,
    ProductName,
    StockQty,
    ReorderLevel
FROM dbo.Products
WHERE StockQty <= ReorderLevel;
GO

/* Single-table view is updatable. CHECK OPTION prevents updates that
   would move a row outside the IsActive = 1 view predicate. */
CREATE OR ALTER VIEW dbo.vw_active_products
AS
SELECT ProductID, ProductName, SellingPrice, StockQty, IsActive
FROM dbo.Products
WHERE IsActive = 1
WITH CHECK OPTION;
GO

/* Demonstrations */
SELECT * FROM dbo.vw_order_summary ORDER BY OrderID;
SELECT * FROM dbo.vw_low_stock ORDER BY ProductID;

-- Valid update: row remains visible in vw_active_products.
UPDATE dbo.vw_active_products
SET SellingPrice = SellingPrice + 10
WHERE ProductID = 1;

-- Expected to fail because IsActive = 0 would violate WITH CHECK OPTION.
-- Uncomment to observe the error:
-- UPDATE dbo.vw_active_products SET IsActive = 0 WHERE ProductID = 1;
