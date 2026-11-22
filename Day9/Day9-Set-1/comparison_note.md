# Comparison Note – Cursor versus Set-Based Processing

## Cursor-based approach

A cursor processes a query result one row at a time. In this assignment, the cursor fetches each pending order older than three days, checks whether a follow-up already exists, and inserts a follow-up row when required.

**Advantages**
- The row-by-row flow is explicit.
- Useful when each row requires a distinct procedural action that cannot reasonably be expressed as a relational operation.
- Can be easier to understand for a small sequential task.

**Disadvantages**
- More code is required to declare, open, fetch, close and deallocate the cursor.
- Row-by-row processing usually adds overhead compared with a single set operation.
- It can hold resources longer and may perform poorly as the number of qualifying orders grows.

## Set-based approach

The set-based procedure uses one `INSERT ... SELECT` statement with a `NOT EXISTS` condition. SQL Server's query engine can optimise the operation across the qualifying set of rows.

**Advantages**
- Shorter and easier to maintain for this requirement.
- Usually more efficient for processing many rows.
- Lets the database engine choose an execution plan for the set operation.

**Disadvantages**
- More complex per-row procedural logic may be harder to express in one statement.
- Correctness still depends on constraints and concurrency handling.

## Conclusion

For the overdue-order follow-up requirement, the set-based `INSERT ... SELECT` is the preferred implementation because all qualifying orders receive the same action. The cursor version is included to demonstrate cursor processing as requested. The unique constraint on `FollowUps.OrderID` provides an additional duplicate-prevention safeguard.
