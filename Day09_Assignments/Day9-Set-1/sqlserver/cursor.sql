/* Task 4: Cursor-based procedure and set-based rewrite */
USE Day9RetailFulfilment;
GO

/* Cursor implementation: walks each pending order older than three days
   and inserts a follow-up record. Unique constraint prevents duplicates. */
CREATE OR ALTER PROCEDURE dbo.usp_CreateOverdueFollowUps_Cursor
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @OrderID INT;
    DECLARE overdue_orders CURSOR LOCAL FAST_FORWARD FOR
        SELECT OrderID
        FROM dbo.Orders
        WHERE OrderStatus = N'Pending'
          AND OrderDate < DATEADD(DAY, -3, SYSDATETIME())
        ORDER BY OrderID;

    OPEN overdue_orders;
    FETCH NEXT FROM overdue_orders INTO @OrderID;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        IF NOT EXISTS
        (
            SELECT 1
            FROM dbo.FollowUps
            WHERE OrderID = @OrderID
        )
        BEGIN
            INSERT INTO dbo.FollowUps (OrderID, Note)
            VALUES (@OrderID, N'Follow up: order has been pending for more than three days.');
        END;

        FETCH NEXT FROM overdue_orders INTO @OrderID;
    END;

    CLOSE overdue_orders;
    DEALLOCATE overdue_orders;
END;
GO

/* Set-based alternative: one INSERT...SELECT statement processes
   all qualifying orders without row-by-row cursor iteration. */
CREATE OR ALTER PROCEDURE dbo.usp_CreateOverdueFollowUps_SetBased
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.FollowUps (OrderID, Note)
    SELECT
        o.OrderID,
        N'Follow up: order has been pending for more than three days.'
    FROM dbo.Orders AS o
    WHERE o.OrderStatus = N'Pending'
      AND o.OrderDate < DATEADD(DAY, -3, SYSDATETIME())
      AND NOT EXISTS
      (
          SELECT 1
          FROM dbo.FollowUps AS f
          WHERE f.OrderID = o.OrderID
      );
END;
GO

/* Run one implementation at a time when comparing.
   Running both is safe because the unique key and NOT EXISTS check
   prevent duplicate follow-up records. */
EXEC dbo.usp_CreateOverdueFollowUps_Cursor;
-- EXEC dbo.usp_CreateOverdueFollowUps_SetBased;

SELECT * FROM dbo.FollowUps ORDER BY FollowUpID;
GO
