# Day 8 – Bank Funds Transfer Assignment

## Deliverables
- `transfer.sql` – SQL Server schema, successful transfer, deliberate rollback demonstration, and SAVEPOINT demonstration.
- `statement_cte.sql` – Monthly statement using a CTE, `ROW_NUMBER()` and `LAG()`.
- `isolation_demo.sql` – READ COMMITTED and SNAPSHOT two-session demonstration.
- `transaction.js` – MongoDB multi-document transfer using a transaction.

## SQL Server execution order
1. Open SSMS and connect to a test database.
2. Run `transfer.sql` from top to bottom.
3. Run `statement_cte.sql` in the same database.
4. For the isolation demo, run the setup in `isolation_demo.sql`, then follow the Session 1 / Session 2 comments. Enable `ALLOW_SNAPSHOT_ISOLATION` for the target database before running the SNAPSHOT example.

## MongoDB execution
1. Use MongoDB 8.0 configured as a replica set or use a sharded cluster.
2. Ensure the database `bank_funds_transfer` contains:
   - `accounts`: documents with `_id` as strings, `accountHolder`, `balance` as Decimal128, and `status` equal to `ACTIVE`.
   - `transactions`: the transaction collection (created automatically on first insert).
3. Install the driver with `npm install mongodb`.
4. Set `MONGODB_URI` to your replica-set connection string and run `node transaction.js`.

Example account documents:
```javascript
db.accounts.insertMany([
  {
    _id: "1001",
    accountHolder: "Alice",
    balance: NumberDecimal("10000.00"),
    status: "ACTIVE"
  },
  {
    _id: "1002",
    accountHolder: "Bob",
    balance: NumberDecimal("5000.00"),
    status: "ACTIVE"
  }
]);
```

## Isolation level notes

### READ COMMITTED
READ COMMITTED prevents dirty reads by allowing a statement to read only committed data. In SQL Server's locking-based READ COMMITTED, shared locks are generally released after each statement. Therefore, if another transaction updates and commits a row between two SELECT statements, the first transaction can see different values on its second read. This is a non-repeatable read.

### SNAPSHOT
SNAPSHOT isolation gives a transaction a consistent view of data as of the time the transaction starts. A concurrent committed update does not change what that transaction sees in later reads. SQL Server must have `ALLOW_SNAPSHOT_ISOLATION` enabled for the database. Row versioning consumes storage and can increase version-store maintenance, especially when transactions run for a long time.

### MongoDB transaction cost
A multi-document transaction provides atomicity across the account documents and transaction records. It has additional coordination, resource, and latency costs compared with a single-document write. It requires a replica set or sharded cluster, uses transaction/session resources, and can increase contention and retry work. Keep transactions short and avoid unnecessary operations inside them. Majority write concern improves durability but may add latency.

## Important testing notes
- Run these scripts only in a test database. `transfer.sql` drops and recreates its two sample tables.
- `transfer.sql` uses fixed sample account IDs 1001–1003.
- `statement_cte.sql` defaults to October 2026 for account 1001. Change the parameters if your test transactions are in another month.
- The SQL SAVEPOINT demonstration intentionally rolls back the fee step while keeping the transfer.
- The MongoDB script expects account IDs as strings and balances stored as Decimal128.
