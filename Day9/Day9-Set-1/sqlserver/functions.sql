/* Task 3: Scalar function and inline table-valued function */
USE Day9RetailFulfilment;
GO

/* Returns the total for one order after applying the supplied tax rate.
   Example: @TaxRate = 0.18 means 18 percent. */
CREATE OR ALTER FUNCTION dbo.fn_OrderTotalWithTax
(
    @OrderID INT,
    @TaxRate DECIMAL(5,4)
)
RETURNS DECIMAL(12,2)
AS
BEGIN
    DECLARE @Subtotal DECIMAL(12,2);

    SELECT @Subtotal = COALESCE(SUM(Quantity * UnitPrice), 0)
    FROM dbo.OrderLines
    WHERE OrderID = @OrderID;

    RETURN ROUND(@Subtotal * (1 + @TaxRate), 2);
END;
GO

/* Inline table-valued function: all order lines for one customer. */
CREATE OR ALTER FUNCTION dbo.fn_CustomerOrders
(
    @CustomerID INT
)
RETURNS TABLE
AS
RETURN
(
    SELECT
        o.OrderID,
        o.OrderDate,
        o.OrderStatus,
        p.ProductName,
        ol.Quantity,
        ol.UnitPrice,
        CAST(ol.Quantity * ol.UnitPrice AS DECIMAL(12,2)) AS LineTotal
    FROM dbo.Orders AS o
    INNER JOIN dbo.OrderLines AS ol
        ON ol.OrderID = o.OrderID
    INNER JOIN dbo.Products AS p
        ON p.ProductID = ol.ProductID
    WHERE o.CustomerID = @CustomerID
);
GO

/* Compare function output with a procedure-style aggregate query.
   A scalar function is convenient inside SELECT expressions; a stored
   procedure is better for multi-step actions, transactions and OUTPUT
   parameters. */
SELECT
    o.OrderID,
    dbo.fn_OrderTotalWithTax(o.OrderID, 0.18) AS TotalWithTax
FROM dbo.Orders AS o
ORDER BY o.OrderID;

SELECT *
FROM dbo.fn_CustomerOrders(1)
ORDER BY OrderDate DESC, OrderID DESC;
GO
