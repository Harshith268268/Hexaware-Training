/*
  Day 10 – Retail Price Change Audit
  SQL Server (T-SQL)

  Self-contained practice schema. Run in a disposable database.
*/
SET NOCOUNT ON;
GO

IF OBJECT_ID('dbo.trg_Products_PriceAudit', 'TR') IS NOT NULL
    DROP TRIGGER dbo.trg_Products_PriceAudit;
GO
IF OBJECT_ID('dbo.Products', 'U') IS NOT NULL
    DROP TABLE dbo.Products;
GO
IF OBJECT_ID('dbo.PriceAudit', 'U') IS NOT NULL
    DROP TABLE dbo.PriceAudit;
GO

CREATE TABLE dbo.Products
(
    ProductID       INT IDENTITY(1,1) PRIMARY KEY,
    ProductName     NVARCHAR(100) NOT NULL,
    CostPrice       DECIMAL(12,2) NOT NULL CHECK (CostPrice >= 0),
    SellingPrice    DECIMAL(12,2) NOT NULL CHECK (SellingPrice >= 0)
);
GO

CREATE TABLE dbo.PriceAudit
(
    AuditID             BIGINT IDENTITY(1,1) PRIMARY KEY,
    ProductID           INT NOT NULL,
    OldSellingPrice     DECIMAL(12,2) NOT NULL,
    NewSellingPrice     DECIMAL(12,2) NOT NULL,
    ChangedAt           DATETIME2(0) NOT NULL
        CONSTRAINT DF_PriceAudit_ChangedAt DEFAULT SYSUTCDATETIME(),
    ChangedBy           SYSNAME NOT NULL
        CONSTRAINT DF_PriceAudit_ChangedBy DEFAULT ORIGINAL_LOGIN()
);
GO

/* Prevent inserts that start below cost. */
CREATE OR ALTER TRIGGER dbo.trg_Products_ValidateInsert
ON dbo.Products
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS
    (
        SELECT 1
        FROM inserted i
        WHERE i.SellingPrice < i.CostPrice
    )
    BEGIN
        ROLLBACK TRANSACTION;
        THROW 51001, 'Selling price cannot be below cost price.', 1;
    END
END;
GO

/* Validate updates and audit only actual selling-price changes. */
CREATE OR ALTER TRIGGER dbo.trg_Products_PriceAudit
ON dbo.Products
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF UPDATE(SellingPrice) OR UPDATE(CostPrice)
    BEGIN
        IF EXISTS
        (
            SELECT 1
            FROM inserted i
            WHERE i.SellingPrice < i.CostPrice
        )
        BEGIN
            ROLLBACK TRANSACTION;
            THROW 51002, 'Update rejected: selling price cannot be below cost price.', 1;
        END;

        INSERT INTO dbo.PriceAudit
            (ProductID, OldSellingPrice, NewSellingPrice, ChangedAt, ChangedBy)
        SELECT
            i.ProductID,
            d.SellingPrice,
            i.SellingPrice,
            SYSUTCDATETIME(),
            ORIGINAL_LOGIN()
        FROM inserted i
        INNER JOIN deleted d ON d.ProductID = i.ProductID
        WHERE i.SellingPrice <> d.SellingPrice;
    END
END;
GO

INSERT INTO dbo.Products (ProductName, CostPrice, SellingPrice)
VALUES
    (N'Wireless Mouse', 400.00, 550.00),
    (N'Keyboard',       700.00, 900.00),
    (N'USB Cable',       80.00, 120.00);
GO

SELECT * FROM dbo.Products ORDER BY ProductID;
GO
