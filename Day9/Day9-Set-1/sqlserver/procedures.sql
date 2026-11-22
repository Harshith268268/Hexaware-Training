/* Task 2: PlaceOrder with input parameters, OUTPUT order number,
   stock validation, inserts and stock update in one TRY/CATCH transaction. */
USE Day9RetailFulfilment;
GO

CREATE OR ALTER PROCEDURE dbo.PlaceOrder
    @CustomerID INT,
    @ProductID INT,
    @Quantity INT,
    @OrderNumber INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    SET @OrderNumber = NULL;

    BEGIN TRY
        IF @Quantity <= 0
            THROW 50001, 'Quantity must be greater than zero.', 1;

        IF NOT EXISTS
        (
            SELECT 1
            FROM dbo.Customers
            WHERE CustomerID = @CustomerID
        )
            THROW 50002, 'Customer does not exist.', 1;

        BEGIN TRANSACTION;

        DECLARE @AvailableStock INT;
        DECLARE @SellingPrice DECIMAL(10,2);

        /* UPDLOCK + HOLDLOCK protects the stock row while this transaction
           checks and reduces inventory. */
        SELECT
            @AvailableStock = StockQty,
            @SellingPrice = SellingPrice
        FROM dbo.Products WITH (UPDLOCK, HOLDLOCK)
        WHERE ProductID = @ProductID
          AND IsActive = 1;

        IF @AvailableStock IS NULL
            THROW 50003, 'Product does not exist or is inactive.', 1;

        IF @AvailableStock < @Quantity
            THROW 50004, 'Insufficient stock for this order.', 1;

        INSERT INTO dbo.Orders (CustomerID, OrderDate, OrderStatus)
        VALUES (@CustomerID, SYSDATETIME(), N'Pending');

        SET @OrderNumber = CONVERT(INT, SCOPE_IDENTITY());

        INSERT INTO dbo.OrderLines (OrderID, ProductID, Quantity, UnitPrice)
        VALUES (@OrderNumber, @ProductID, @Quantity, @SellingPrice);

        UPDATE dbo.Products
        SET StockQty = StockQty - @Quantity
        WHERE ProductID = @ProductID;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF XACT_STATE() <> 0
            ROLLBACK TRANSACTION;

        SET @OrderNumber = NULL;
        THROW;
    END CATCH
END;
GO

/* Test the procedure. */
DECLARE @NewOrderNumber INT;

EXEC dbo.PlaceOrder
    @CustomerID = 1,
    @ProductID = 1,
    @Quantity = 2,
    @OrderNumber = @NewOrderNumber OUTPUT;

SELECT @NewOrderNumber AS CreatedOrderNumber;
SELECT * FROM dbo.vw_order_summary WHERE OrderID = @NewOrderNumber;
GO

/* Optional extension for multi-line orders:
   A table-valued parameter can be added if the assignment is extended
   to place several products in one order. The requested simple signature
   above intentionally uses one product and quantity per call. */
