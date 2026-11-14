
USE BankBranchDB;
GO

-- 2. Customer table
CREATE TABLE Customer (
    Customer_ID INT IDENTITY(1,1) PRIMARY KEY,
    Customer_Name VARCHAR(100) NOT NULL,
    Address VARCHAR(200) NOT NULL
);

-- 3. Branch table
CREATE TABLE Branch (
    Branch_ID INT IDENTITY(1,1) PRIMARY KEY,
    Branch_Name VARCHAR(100) NOT NULL UNIQUE
);

-- 4. Manager table
CREATE TABLE Manager (
    Manager_ID INT IDENTITY(1,1) PRIMARY KEY,
    Manager_Name VARCHAR(100) NOT NULL,
    Branch_ID INT NOT NULL,
    FOREIGN KEY (Branch_ID)
        REFERENCES Branch(Branch_ID)
        ON DELETE CASCADE
);

-- 5. Account table
CREATE TABLE Account (
    Account_No VARCHAR(20) PRIMARY KEY,
    Account_Type VARCHAR(20) NOT NULL,
    Branch_ID INT NOT NULL,
    Manager_ID INT NOT NULL,
    Balance DECIMAL(12,2) NOT NULL
        CHECK (Balance >= 0),
    FOREIGN KEY (Branch_ID)
        REFERENCES Branch(Branch_ID),
    FOREIGN KEY (Manager_ID)
        REFERENCES Manager(Manager_ID)
);

-- 6. AccountHolder table
CREATE TABLE AccountHolder (
    Customer_ID INT NOT NULL,
    Account_No VARCHAR(20) NOT NULL,
    PRIMARY KEY (Customer_ID, Account_No),
    FOREIGN KEY (Customer_ID)
        REFERENCES Customer(Customer_ID)
        ON DELETE CASCADE,
    FOREIGN KEY (Account_No)
        REFERENCES Account(Account_No)
        ON DELETE CASCADE
);

-- 7. Transactions table
CREATE TABLE Transactions (
    Transaction_ID INT IDENTITY(1,1) PRIMARY KEY,
    Account_No VARCHAR(20) NOT NULL,
    Transaction_Type VARCHAR(30) NOT NULL,
    Transaction_Date DATE NOT NULL,
    Amount DECIMAL(12,2) NOT NULL
        CHECK (Amount > 0),
    FOREIGN KEY (Account_No)
        REFERENCES Account(Account_No)
        ON DELETE CASCADE
);

-- 8. Verify all tables
SELECT TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE';
GO


USE BankBranchDB;
GO

-- 1. Create a demo table
CREATE TABLE IdentityDemo (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    Name VARCHAR(50)
);

-- 2. Insert sample records
INSERT INTO IdentityDemo (Name)
VALUES ('Harshith'), ('Rahul'), ('Priya');

SELECT * FROM IdentityDemo;

-- 3. DELETE: removes rows but does not reset identity
DELETE FROM IdentityDemo;

INSERT INTO IdentityDemo (Name)
VALUES ('Arun');

SELECT * FROM IdentityDemo;
-- ID continues from 4

-- 4. TRUNCATE: removes all rows and resets identity
TRUNCATE TABLE IdentityDemo;

INSERT INTO IdentityDemo (Name)
VALUES ('Kiran');

SELECT * FROM IdentityDemo;
-- ID resets to 1

-- 5. ROLLBACK: undo DELETE operation
BEGIN TRANSACTION;

DELETE FROM IdentityDemo;

SELECT * FROM IdentityDemo;
-- Table is temporarily empty

ROLLBACK TRANSACTION;

SELECT * FROM IdentityDemo;
-- Record is restored

-- 6. DROP: removes the entire table
DROP TABLE IdentityDemo;
GO



USE BankBranchDB;
GO

-- INSERT records
INSERT INTO Customer (Customer_Name, Address)
VALUES
('Harshith', 'Chennai'),
('Rahul', 'Bangalore'),
('Priya', 'Hyderabad');

-- SELECT all records
SELECT * FROM Customer;

-- SELECT using WHERE
SELECT * FROM Customer
WHERE Customer_Name = 'Harshith';

-- UPDATE a record
UPDATE Customer
SET Address = 'Coimbatore'
WHERE Customer_Name = 'Rahul';

SELECT * FROM Customer;

-- DELETE a record
DELETE FROM Customer
WHERE Customer_Name = 'Priya';

SELECT * FROM Customer;
GO