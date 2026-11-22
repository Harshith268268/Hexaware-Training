/*
Day 8 Assignment - Transaction Isolation Demonstration
Platform: Microsoft SQL Server 2025

Run the setup once. Then open two SSMS query windows connected to the same
database and run the Session 1 and Session 2 sections in the indicated order.
*/

SET NOCOUNT ON;

IF OBJECT_ID('dbo.IsolationDemo', 'U') IS NOT NULL
    DROP TABLE dbo.IsolationDemo;

CREATE TABLE dbo.IsolationDemo
(
    AccountId INT PRIMARY KEY,
    Balance DECIMAL(18,2) NOT NULL
);

INSERT INTO dbo.IsolationDemo (AccountId, Balance)
VALUES (9001, 1000.00), (9002, 500.00);
GO

/*
A. READ COMMITTED - two-session example

SESSION 1: Run this first. It reads the committed balance, waits, and reads
again. READ COMMITTED does not keep a transaction-wide snapshot.
*/
-- SESSION 1
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
BEGIN TRANSACTION;

SELECT 'Session 1 - first read' AS Step, Balance
FROM dbo.IsolationDemo
WHERE AccountId = 9001;

WAITFOR DELAY '00:00:15';

SELECT 'Session 1 - second read' AS Step, Balance
FROM dbo.IsolationDemo
WHERE AccountId = 9001;

COMMIT TRANSACTION;
GO

/*
SESSION 2: While Session 1 is waiting during its 15-second delay, run this
in the second SSMS query window. Session 1's second read can see 1200.00.
*/
-- SESSION 2
-- UPDATE dbo.IsolationDemo
-- SET Balance = 1200.00
-- WHERE AccountId = 9001;
-- GO

/*
B. SNAPSHOT - enable the database option once.
Run this statement outside an active transaction. Replace CURRENT_DATABASE
with the actual database name if you prefer to run it explicitly.
*/
-- ALTER DATABASE CURRENT_DATABASE SET ALLOW_SNAPSHOT_ISOLATION ON;
GO

/*
After enabling ALLOW_SNAPSHOT_ISOLATION:

SESSION 1: Run first. During the delay, run the Session 2 UPDATE below.
The second SELECT in Session 1 continues to see the original snapshot value.
*/
-- SESSION 1
-- SET TRANSACTION ISOLATION LEVEL SNAPSHOT;
-- BEGIN TRANSACTION;
-- SELECT 'Session 1 - first snapshot read' AS Step, Balance
-- FROM dbo.IsolationDemo WHERE AccountId = 9001;
-- WAITFOR DELAY '00:00:15';
-- SELECT 'Session 1 - second snapshot read' AS Step, Balance
-- FROM dbo.IsolationDemo WHERE AccountId = 9001;
-- COMMIT TRANSACTION;

/*
SESSION 2: Run while Session 1 is waiting.
*/
-- SESSION 2
-- UPDATE dbo.IsolationDemo
-- SET Balance = 1400.00
-- WHERE AccountId = 9001;
-- GO

/*
Expected observations:
- READ COMMITTED: Session 1's second read can see the newly committed 1200.00.
  This is a non-repeatable read.
- SNAPSHOT: Session 1 sees the same transaction-start snapshot value in both
  reads, even if Session 2 commits an update during the transaction.
- SNAPSHOT uses row versions. This can increase version-store usage in tempdb
  (or the persistent version store when Accelerated Database Recovery is used),
  and long-running transactions can retain versions for longer.
*/
