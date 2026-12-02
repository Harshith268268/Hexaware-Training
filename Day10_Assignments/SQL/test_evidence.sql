/*
  Run after triggers.sql.
  Execute each section separately in SSMS to capture evidence.
*/
SET NOCOUNT ON;
GO

PRINT 'TEST 1: Valid price change should succeed and create an audit row';
UPDATE dbo.Products
SET SellingPrice = 600.00
WHERE ProductID = 1;

SELECT * FROM dbo.Products WHERE ProductID = 1;
SELECT * FROM dbo.PriceAudit WHERE ProductID = 1 ORDER BY AuditID;
GO

PRINT 'TEST 2: Below-cost price change should be rejected';
BEGIN TRY
    UPDATE dbo.Products
    SET SellingPrice = 350.00
    WHERE ProductID = 1;
END TRY
BEGIN CATCH
    SELECT
        ERROR_NUMBER() AS ErrorNumber,
        ERROR_MESSAGE() AS ErrorMessage;
END CATCH;

-- The selling price should remain 600.00 after the rejected transaction.
SELECT * FROM dbo.Products WHERE ProductID = 1;
GO

PRINT 'TEST 3: Updating a non-price field should not create a price audit row';
DECLARE @BeforeCount BIGINT =
    (SELECT COUNT_BIG(*) FROM dbo.PriceAudit WHERE ProductID = 2);

UPDATE dbo.Products
SET ProductName = N'Keyboard - Updated'
WHERE ProductID = 2;

SELECT
    @BeforeCount AS AuditRowsBefore,
    (SELECT COUNT_BIG(*) FROM dbo.PriceAudit WHERE ProductID = 2) AS AuditRowsAfter;
GO

PRINT 'TEST 4: Multi-row valid price update should audit each changed product';
UPDATE dbo.Products
SET SellingPrice = SellingPrice + 10.00
WHERE ProductID IN (2, 3);

SELECT * FROM dbo.PriceAudit ORDER BY AuditID;
GO
