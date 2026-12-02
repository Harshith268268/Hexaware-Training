/* Day 9 – Set 1: Retail Order Fulfilment
   SQL Server 2025 / T-SQL
   Run this setup script before the other SQL scripts.
*/

IF DB_ID(N'Day9RetailFulfilment') IS NULL
BEGIN
    CREATE DATABASE Day9RetailFulfilment;
END;
GO

USE Day9RetailFulfilment;
GO

DROP VIEW IF EXISTS dbo.vw_order_summary;
DROP VIEW IF EXISTS dbo.vw_low_stock;
DROP VIEW IF EXISTS dbo.vw_active_products;
GO

DROP PROCEDURE IF EXISTS dbo.PlaceOrder;
DROP PROCEDURE IF EXISTS dbo.usp_CreateOverdueFollowUps_Cursor;
DROP PROCEDURE IF EXISTS dbo.usp_CreateOverdueFollowUps_SetBased;
GO

DROP FUNCTION IF EXISTS dbo.fn_OrderTotalWithTax;
DROP FUNCTION IF EXISTS dbo.fn_CustomerOrders;
GO

DROP TABLE IF EXISTS dbo.FollowUps;
DROP TABLE IF EXISTS dbo.OrderLines;
DROP TABLE IF EXISTS dbo.Orders;
DROP TABLE IF EXISTS dbo.Products;
DROP TABLE IF EXISTS dbo.Suppliers;
DROP TABLE IF EXISTS dbo.Customers;
GO

CREATE TABLE dbo.Suppliers
(
    SupplierID   INT IDENTITY(1,1) PRIMARY KEY,
    SupplierName NVARCHAR(100) NOT NULL,
    ContactEmail NVARCHAR(150) NULL
);

CREATE TABLE dbo.Customers
(
    CustomerID   INT IDENTITY(1,1) PRIMARY KEY,
    CustomerName NVARCHAR(100) NOT NULL,
    Email        NVARCHAR(150) NOT NULL UNIQUE
);

CREATE TABLE dbo.Products
(
    ProductID    INT IDENTITY(1,1) PRIMARY KEY,
    ProductName  NVARCHAR(120) NOT NULL,
    SupplierID   INT NOT NULL,
    CostPrice    DECIMAL(10,2) NOT NULL CHECK (CostPrice >= 0),
    SellingPrice DECIMAL(10,2) NOT NULL CHECK (SellingPrice >= 0),
    StockQty     INT NOT NULL CHECK (StockQty >= 0),
    ReorderLevel INT NOT NULL DEFAULT 5 CHECK (ReorderLevel >= 0),
    IsActive     BIT NOT NULL DEFAULT 1,
    CONSTRAINT FK_Products_Suppliers
        FOREIGN KEY (SupplierID) REFERENCES dbo.Suppliers(SupplierID)
);

CREATE TABLE dbo.Orders
(
    OrderID     INT IDENTITY(1001,1) PRIMARY KEY,
    CustomerID  INT NOT NULL,
    OrderDate   DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    OrderStatus NVARCHAR(20) NOT NULL DEFAULT N'Pending'
        CHECK (OrderStatus IN (N'Pending', N'Processing', N'Shipped', N'Completed', N'Cancelled')),
    CONSTRAINT FK_Orders_Customers
        FOREIGN KEY (CustomerID) REFERENCES dbo.Customers(CustomerID)
);

CREATE TABLE dbo.OrderLines
(
    OrderLineID INT IDENTITY(1,1) PRIMARY KEY,
    OrderID     INT NOT NULL,
    ProductID   INT NOT NULL,
    Quantity    INT NOT NULL CHECK (Quantity > 0),
    UnitPrice   DECIMAL(10,2) NOT NULL CHECK (UnitPrice >= 0),
    CONSTRAINT FK_OrderLines_Orders
        FOREIGN KEY (OrderID) REFERENCES dbo.Orders(OrderID),
    CONSTRAINT FK_OrderLines_Products
        FOREIGN KEY (ProductID) REFERENCES dbo.Products(ProductID)
);

CREATE TABLE dbo.FollowUps
(
    FollowUpID   INT IDENTITY(1,1) PRIMARY KEY,
    OrderID      INT NOT NULL,
    FollowUpDate DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    Note         NVARCHAR(250) NOT NULL,
    CONSTRAINT FK_FollowUps_Orders
        FOREIGN KEY (OrderID) REFERENCES dbo.Orders(OrderID),
    CONSTRAINT UQ_FollowUps_Order UNIQUE (OrderID)
);
GO

INSERT INTO dbo.Suppliers (SupplierName, ContactEmail)
VALUES
(N'Northstar Wholesale', N'sales@northstar.example'),
(N'BlueRiver Distributors', N'orders@blueriver.example'),
(N'Urban Goods Supply', N'contact@urbangoods.example');

INSERT INTO dbo.Customers (CustomerName, Email)
VALUES
(N'Asha Kumar', N'asha@example.test'),
(N'Ravi Menon', N'ravi@example.test'),
(N'Meera Shah', N'meera@example.test');

INSERT INTO dbo.Products
    (ProductName, SupplierID, CostPrice, SellingPrice, StockQty, ReorderLevel)
VALUES
(N'Wireless Mouse', 1, 350.00, 599.00, 20, 5),
(N'USB-C Cable', 2, 90.00, 199.00, 4, 8),
(N'Laptop Stand', 3, 500.00, 899.00, 12, 4),
(N'Keyboard', 1, 650.00, 999.00, 3, 5);

-- Deliberately older pending orders allow the follow-up task to be tested.
INSERT INTO dbo.Orders (CustomerID, OrderDate, OrderStatus)
VALUES
(1, DATEADD(DAY, -5, SYSDATETIME()), N'Pending'),
(2, DATEADD(DAY, -2, SYSDATETIME()), N'Pending'),
(3, DATEADD(DAY, -7, SYSDATETIME()), N'Processing');

INSERT INTO dbo.OrderLines (OrderID, ProductID, Quantity, UnitPrice)
VALUES
(1001, 1, 1, 599.00),
(1002, 2, 2, 199.00),
(1003, 3, 1, 899.00);
GO

SELECT N'Setup completed' AS SetupStatus;
SELECT * FROM dbo.Products;
SELECT * FROM dbo.Orders;
