# Day 9 – Set 1: Retail Order Fulfilment

**Topics:** SQL Server 2025 views, stored procedures, functions and cursors; MongoDB 8.0 views.

This package implements the tasks visible in the supplied Day 9 screenshot for **Set 1 – Retail Order Fulfilment**.

## Folder contents

- `sqlserver/00_setup_schema_and_sample_data.sql` – creates the database objects and sample data.
- `sqlserver/views.sql` – creates the two requested views and demonstrates an updatable view with `WITH CHECK OPTION`.
- `sqlserver/procedures.sql` – creates `PlaceOrder` with input parameters, an OUTPUT order number, stock validation and a transaction using `TRY...CATCH`.
- `sqlserver/functions.sql` – creates the scalar total-with-tax function and inline table-valued customer-orders function; includes a comparison query.
- `sqlserver/cursor.sql` – cursor-based follow-up procedure and set-based rewrite.
- `mongodb/mongo_view.js` – sample MongoDB documents, `db.createView()` and verification query.
- `comparison_note.md` – cursor versus set-based processing note.

## Run SQL Server scripts

Use SQL Server Management Studio (SSMS) or Azure Data Studio connected to a SQL Server instance.

Run these scripts in order:

1. `sqlserver/00_setup_schema_and_sample_data.sql`
2. `sqlserver/views.sql`
3. `sqlserver/procedures.sql`
4. `sqlserver/functions.sql`
5. `sqlserver/cursor.sql`

The setup script creates/uses database `Day9RetailFulfilment`. The scripts are written for SQL Server T-SQL. Run each file as a separate query window or execute the complete file.

### Test PlaceOrder

After running `procedures.sql`, execute:

```sql
DECLARE @NewOrderNo INT;

EXEC dbo.PlaceOrder
    @CustomerID = 1,
    @ProductID = 1,
    @Quantity = 2,
    @OrderNumber = @NewOrderNo OUTPUT;

SELECT @NewOrderNo AS CreatedOrderNumber;
```

The procedure uses a single product per call to keep the requested input/output interface straightforward. It inserts the order and order line and reduces stock within one transaction. The TVP type is included as an extensible alternative for multi-line orders in the procedure script comments.

### Test functions

```sql
SELECT dbo.fn_OrderTotalWithTax(1, 0.18) AS TotalWithTax;

SELECT *
FROM dbo.fn_CustomerOrders(1);
```

### Test cursor and set-based version

```sql
EXEC dbo.usp_CreateOverdueFollowUps_Cursor;
EXEC dbo.usp_CreateOverdueFollowUps_SetBased;
SELECT * FROM dbo.FollowUps ORDER BY FollowUpID;
```

The cursor and set-based procedures both use a three-day threshold and avoid creating duplicate follow-up rows for the same order.

## Run MongoDB script

Open `mongosh`, connect to your MongoDB 8.0 instance, then run:

```javascript
load("FULL_PATH_TO/mongodb/mongo_view.js")
```

Alternatively, copy and paste the script into `mongosh`. It uses database `day9_retail` and collection `orders`. It creates a view named `order_status_counts`.

## Notes

- Sample names, orders, quantities and prices are demonstration data, not real customer data.
- The assignment screenshot only shows the full task list for Set 1. The heading for Set 2 is visible, but its complete requirements are not. This package therefore covers Set 1 only.
- For an academic submission, add screenshots from your own SQL Server and MongoDB execution rather than presenting the sample output as if it were executed on your machine.
