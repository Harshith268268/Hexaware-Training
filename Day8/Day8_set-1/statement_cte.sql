/*
Day 8 Assignment - Monthly Statement using CTE and Window Functions
Platform: Microsoft SQL Server 2025
Deliverable: statement_cte.sql

Run after transfer.sql in the same database.
The CTE calculates a row number and the previous recorded balance for
each account. The final query filters the requested statement month.
*/

SET NOCOUNT ON;
GO

/* Statement parameters. Change these values as required. */
DECLARE
    @AccountId INT = 1001,
    @StatementMonth DATE = DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1);

DECLARE @MonthStart DATE = DATEFROMPARTS(YEAR(@StatementMonth), MONTH(@StatementMonth), 1);
DECLARE @NextMonth DATE = DATEADD(MONTH, 1, @MonthStart);

;WITH AccountStatement AS
(
    SELECT
        t.TransactionId,
        t.AccountId,
        t.TransactionDate,
        t.TransactionType,
        t.Amount,
        t.BalanceAfter,
        t.ReferenceNo,
        t.Description,

        ROW_NUMBER() OVER
        (
            PARTITION BY t.AccountId
            ORDER BY t.TransactionDate, t.TransactionId
        ) AS TransactionRowNumber,

        LAG(t.BalanceAfter, 1) OVER
        (
            PARTITION BY t.AccountId
            ORDER BY t.TransactionDate, t.TransactionId
        ) AS PreviousTransactionBalance

    FROM dbo.BankTransactions AS t
    WHERE t.AccountId = @AccountId
)
SELECT
    TransactionRowNumber,
    AccountId,
    TransactionDate,
    TransactionType,
    Amount,
    PreviousTransactionBalance,
    BalanceAfter AS CurrentBalance,
    ReferenceNo,
    Description
FROM AccountStatement
WHERE TransactionDate >= @MonthStart
  AND TransactionDate < @NextMonth
ORDER BY TransactionDate, TransactionId;
GO

/*
Notes:
1. ROW_NUMBER() assigns a sequential number to each transaction per account.
2. LAG(BalanceAfter) returns the balance recorded by the previous transaction.
3. TransactionId is included in the ordering to make ordering deterministic
   when two transactions have the same TransactionDate.
4. The window calculations are performed in the CTE before the outer
   statement-month filter, so the first transaction in the month can show
   the previous transaction's balance from an earlier month.
*/
