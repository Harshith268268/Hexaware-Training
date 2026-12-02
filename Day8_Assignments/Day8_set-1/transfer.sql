/*
Day 8 Assignment - Set 1: Bank Funds Transfer
Platform: Microsoft SQL Server 2025
Deliverable: transfer.sql

Run this script in a test database in SQL Server Management Studio (SSMS).
It creates sample tables/data, demonstrates a successful transfer, a deliberate
failure with rollback, and a SAVEPOINT rollback of only the fee-posting step.
*/

SET NOCOUNT ON;
SET XACT_ABORT OFF;
GO

/* ---------------------------------------------------------------
   1. Create sample tables
   --------------------------------------------------------------- */

IF OBJECT_ID('dbo.BankTransactions', 'U') IS NOT NULL
    DROP TABLE dbo.BankTransactions;

IF OBJECT_ID('dbo.BankAccounts', 'U') IS NOT NULL
    DROP TABLE dbo.BankAccounts;
GO

CREATE TABLE dbo.BankAccounts
(
    AccountId       INT             NOT NULL PRIMARY KEY,
    AccountHolder   NVARCHAR(100)   NOT NULL,
    Balance         DECIMAL(18,2)   NOT NULL,
    AccountStatus   VARCHAR(20)     NOT NULL,
    CONSTRAINT CK_BankAccounts_Balance CHECK (Balance >= 0),
    CONSTRAINT CK_BankAccounts_Status CHECK (AccountStatus IN ('ACTIVE', 'BLOCKED', 'CLOSED'))
);
GO

CREATE TABLE dbo.BankTransactions
(
    TransactionId   BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    AccountId       INT             NOT NULL,
    TransactionType VARCHAR(20)     NOT NULL,
    Amount          DECIMAL(18,2)   NOT NULL,
    BalanceAfter    DECIMAL(18,2)   NOT NULL,
    ReferenceNo     UNIQUEIDENTIFIER NOT NULL,
    TransactionDate DATETIME2(0)    NOT NULL
        CONSTRAINT DF_BankTransactions_Date DEFAULT SYSDATETIME(),
    Description     NVARCHAR(200)   NULL,
    CONSTRAINT FK_BankTransactions_Account
        FOREIGN KEY (AccountId) REFERENCES dbo.BankAccounts(AccountId),
    CONSTRAINT CK_BankTransactions_Amount CHECK (Amount > 0)
);
GO

/* Sample accounts: Alice has enough funds; Bob is the receiver. */
INSERT INTO dbo.BankAccounts (AccountId, AccountHolder, Balance, AccountStatus)
VALUES
    (1001, N'Alice', 10000.00, 'ACTIVE'),
    (1002, N'Bob',    5000.00, 'ACTIVE'),
    (1003, N'Charlie', 200.00, 'BLOCKED');
GO

/* ---------------------------------------------------------------
   2. Successful transfer using BEGIN TRAN, COMMIT, TRY...CATCH,
      validation and THROW
   --------------------------------------------------------------- */

DECLARE
    @FromAccountId INT = 1001,
    @ToAccountId   INT = 1002,
    @Amount        DECIMAL(18,2) = 1500.00,
    @ReferenceNo   UNIQUEIDENTIFIER = NEWID(),
    @FromBalance   DECIMAL(18,2),
    @FromStatus    VARCHAR(20),
    @ToStatus      VARCHAR(20);

BEGIN TRY
    BEGIN TRANSACTION;

    /* Lock both account rows while validating and updating. */
    SELECT
        @FromBalance = Balance,
        @FromStatus = AccountStatus
    FROM dbo.BankAccounts WITH (UPDLOCK, HOLDLOCK)
    WHERE AccountId = @FromAccountId;

    SELECT @ToStatus = AccountStatus
    FROM dbo.BankAccounts WITH (UPDLOCK, HOLDLOCK)
    WHERE AccountId = @ToAccountId;

    IF @FromBalance IS NULL
        THROW 50001, 'Source account does not exist.', 1;

    IF @ToStatus IS NULL
        THROW 50002, 'Destination account does not exist.', 1;

    IF @FromStatus <> 'ACTIVE'
        THROW 50003, 'Source account is not active.', 1;

    IF @ToStatus <> 'ACTIVE'
        THROW 50004, 'Destination account is not active.', 1;

    IF @FromAccountId = @ToAccountId
        THROW 50005, 'Source and destination accounts must be different.', 1;

    IF @Amount <= 0
        THROW 50006, 'Transfer amount must be greater than zero.', 1;

    IF @FromBalance < @Amount
        THROW 50007, 'Insufficient balance in source account.', 1;

    UPDATE dbo.BankAccounts
    SET Balance = Balance - @Amount
    WHERE AccountId = @FromAccountId;

    INSERT INTO dbo.BankTransactions
        (AccountId, TransactionType, Amount, BalanceAfter, ReferenceNo, Description)
    SELECT AccountId, 'DEBIT', @Amount, Balance, @ReferenceNo, N'Funds transfer debit'
    FROM dbo.BankAccounts
    WHERE AccountId = @FromAccountId;

    UPDATE dbo.BankAccounts
    SET Balance = Balance + @Amount
    WHERE AccountId = @ToAccountId;

    INSERT INTO dbo.BankTransactions
        (AccountId, TransactionType, Amount, BalanceAfter, ReferenceNo, Description)
    SELECT AccountId, 'CREDIT', @Amount, Balance, @ReferenceNo, N'Funds transfer credit'
    FROM dbo.BankAccounts
    WHERE AccountId = @ToAccountId;

    COMMIT TRANSACTION;
    PRINT 'SUCCESS: Funds transfer completed and committed.';
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0
        ROLLBACK TRANSACTION;

    PRINT 'ERROR: Transfer failed. Transaction rolled back.';
    THROW;
END CATCH;
GO

SELECT AccountId, AccountHolder, Balance, AccountStatus
FROM dbo.BankAccounts
ORDER BY AccountId;
GO

/* ---------------------------------------------------------------
   3. Deliberate failure after debit.
      The debit is rolled back, so the source balance is unchanged.
   --------------------------------------------------------------- */

DECLARE
    @FailureSourceId INT = 1001,
    @FailureAmount   DECIMAL(18,2) = 500.00,
    @BalanceBefore   DECIMAL(18,2),
    @BalanceAfter    DECIMAL(18,2);

SELECT @BalanceBefore = Balance
FROM dbo.BankAccounts
WHERE AccountId = @FailureSourceId;

PRINT 'Balance before deliberate failure: ' + CONVERT(VARCHAR(30), @BalanceBefore);

BEGIN TRY
    BEGIN TRANSACTION;

    UPDATE dbo.BankAccounts
    SET Balance = Balance - @FailureAmount
    WHERE AccountId = @FailureSourceId
      AND AccountStatus = 'ACTIVE'
      AND Balance >= @FailureAmount;

    IF @@ROWCOUNT <> 1
        THROW 50010, 'Debit could not be completed.', 1;

    PRINT 'Debit executed inside the transaction.';

    /* Simulate a failure after the debit but before the credit. */
    THROW 50011, 'DEMO ERROR: Simulated failure after debit.', 1;

    COMMIT TRANSACTION; -- Not reached because THROW transfers control to CATCH.
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0
        ROLLBACK TRANSACTION;

    PRINT 'Expected demonstration error: ' + ERROR_MESSAGE();
    PRINT 'ROLLBACK executed.';
END CATCH;

SELECT @BalanceAfter = Balance
FROM dbo.BankAccounts
WHERE AccountId = @FailureSourceId;

SELECT
    @BalanceBefore AS BalanceBeforeFailure,
    @BalanceAfter AS BalanceAfterRollback,
    CASE
        WHEN @BalanceBefore = @BalanceAfter THEN 'PASS - Balance unchanged'
        ELSE 'FAIL - Balance changed'
    END AS RollbackVerification;
GO

/* ---------------------------------------------------------------
   4. SAVEPOINT demonstration.
      Transfer is retained, but only the fee-posting step is undone.
   --------------------------------------------------------------- */

DECLARE
    @SaveSourceId INT = 1001,
    @SaveTargetId INT = 1002,
    @SaveAmount   DECIMAL(18,2) = 1000.00,
    @FeeAmount    DECIMAL(18,2) = 25.00,
    @SaveRef      UNIQUEIDENTIFIER = NEWID(),
    @SaveSourceBalance DECIMAL(18,2),
    @SaveTargetStatus VARCHAR(20);

BEGIN TRY
    BEGIN TRANSACTION;

    SELECT @SaveSourceBalance = Balance
    FROM dbo.BankAccounts WITH (UPDLOCK, HOLDLOCK)
    WHERE AccountId = @SaveSourceId
      AND AccountStatus = 'ACTIVE';

    SELECT @SaveTargetStatus = AccountStatus
    FROM dbo.BankAccounts WITH (UPDLOCK, HOLDLOCK)
    WHERE AccountId = @SaveTargetId;

    IF @SaveSourceBalance IS NULL
        THROW 50020, 'Source account is missing or inactive.', 1;

    IF @SaveTargetStatus IS NULL OR @SaveTargetStatus <> 'ACTIVE'
        THROW 50021, 'Destination account is missing or not active.', 1;

    IF @SaveSourceId = @SaveTargetId
        THROW 50022, 'Accounts must be different.', 1;

    IF @SaveSourceBalance < @SaveAmount
        THROW 50023, 'Insufficient balance for SAVEPOINT transfer.', 1;

    /* Main transfer: debit source and credit destination. */
    UPDATE dbo.BankAccounts
    SET Balance = Balance - @SaveAmount
    WHERE AccountId = @SaveSourceId;

    INSERT INTO dbo.BankTransactions
        (AccountId, TransactionType, Amount, BalanceAfter, ReferenceNo, Description)
    SELECT AccountId, 'DEBIT', @SaveAmount, Balance, @SaveRef, N'SAVEPOINT demo transfer debit'
    FROM dbo.BankAccounts
    WHERE AccountId = @SaveSourceId;

    UPDATE dbo.BankAccounts
    SET Balance = Balance + @SaveAmount
    WHERE AccountId = @SaveTargetId;

    INSERT INTO dbo.BankTransactions
        (AccountId, TransactionType, Amount, BalanceAfter, ReferenceNo, Description)
    SELECT AccountId, 'CREDIT', @SaveAmount, Balance, @SaveRef, N'SAVEPOINT demo transfer credit'
    FROM dbo.BankAccounts
    WHERE AccountId = @SaveTargetId;

    /* Mark the point after the transfer but before fee posting. */
    SAVE TRANSACTION AfterTransfer;

    /* Optional fee-posting step. */
    UPDATE dbo.BankAccounts
    SET Balance = Balance - @FeeAmount
    WHERE AccountId = @SaveSourceId
      AND Balance >= @FeeAmount;

    IF @@ROWCOUNT <> 1
        THROW 50024, 'Fee could not be posted.', 1;

    INSERT INTO dbo.BankTransactions
        (AccountId, TransactionType, Amount, BalanceAfter, ReferenceNo, Description)
    SELECT AccountId, 'FEE', @FeeAmount, Balance, @SaveRef, N'Temporary transfer fee posting'
    FROM dbo.BankAccounts
    WHERE AccountId = @SaveSourceId;

    /* Undo fee debit and fee ledger row, but retain transfer operations. */
    ROLLBACK TRANSACTION AfterTransfer;

    COMMIT TRANSACTION;
    PRINT 'SUCCESS: Transfer committed; fee-posting step rolled back to SAVEPOINT.';
END TRY
BEGIN CATCH
    IF XACT_STATE() = 1
        ROLLBACK TRANSACTION;
    ELSE IF XACT_STATE() = -1
        ROLLBACK TRANSACTION;

    PRINT 'SAVEPOINT demonstration failed: ' + ERROR_MESSAGE();
    THROW;
END CATCH;
GO

/* Evidence: balances and transaction rows after the SAVEPOINT demo. */
SELECT AccountId, AccountHolder, Balance
FROM dbo.BankAccounts
WHERE AccountId IN (1001, 1002)
ORDER BY AccountId;

SELECT TransactionId, AccountId, TransactionType, Amount,
       BalanceAfter, ReferenceNo, TransactionDate, Description
FROM dbo.BankTransactions
ORDER BY TransactionId;
GO
