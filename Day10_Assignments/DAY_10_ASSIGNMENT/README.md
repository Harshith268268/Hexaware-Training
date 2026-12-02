# Day 10 – Set 1: Retail Price Change Audit

**Student:** N. Harshith  
**Assignment:** Retail Price Change Audit  
**Topics:** SQL Server triggers, audit logging, below-cost price validation, MongoDB Change Streams

## Objective
Build a small audit workflow that:
1. Records product price changes in an audit table.
2. Rejects a price update when the new selling price is below the product's cost price.
3. Demonstrates MongoDB Change Streams for monitoring document changes.

## Folder structure
```text
DAY_10_ASSIGNMENT/
├── README.md
├── SQL/
│   ├── triggers.sql
│   └── test_evidence.sql
├── MongoDB/
│   └── watch_changes.js
└── Screenshots/
    └── (add execution screenshots here)
```

## SQL Server setup
1. Open SQL Server Management Studio (SSMS).
2. Create or select a practice database.
3. Run `SQL/triggers.sql`.
4. Run `SQL/test_evidence.sql` statement by statement.
5. Inspect `dbo.PriceAudit` after a valid price update.
6. Confirm that an update below cost is rejected and does not change the product row.

### Assumed schema
This self-contained exercise creates:
- `dbo.Products(ProductID, ProductName, CostPrice, SellingPrice)`
- `dbo.PriceAudit(AuditID, ProductID, OldSellingPrice, NewSellingPrice, ChangedAt, ChangedBy)`

The schema is included because the reference assignment summary identifies the trigger and audit requirements but does not expose a complete database schema. You can adapt the table/column names if your trainer supplied a different schema.

## MongoDB setup
Change Streams require a replica set (or a sharded cluster). For a local standalone MongoDB server, initialize a single-node replica set first:
```javascript
// Run in mongosh, once:
rs.initiate()
```
Then run:
```bash
mongosh "mongodb://localhost:27017/?replicaSet=rs0" MongoDB/watch_changes.js
```
If your local replica set has a different name or connection string, update the URI in the script.

## Evidence to capture
Save screenshots in `Screenshots/` showing:
- Trigger creation completed successfully.
- A valid price update and corresponding audit row.
- A below-cost update rejected by the trigger.
- MongoDB Change Stream output after inserting/updating a document.

## Notes
- Run the SQL setup in a disposable practice database.
- The SQL trigger uses a set-based implementation and supports multi-row updates.
- The MongoDB script watches the `retail.products` collection. Create that database and collection before testing.
