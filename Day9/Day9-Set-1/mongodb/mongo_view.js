/*
 Day 9 – Set 1: MongoDB 8.0 view
 Run in mongosh after connecting to MongoDB 8.0.
*/

db = db.getSiblingDB("day9_retail");

// Reset the demonstration collection so the script can be re-run.
db.orders.drop();

db.orders.insertMany([
  {
    orderId: 1001,
    customerId: 1,
    status: "Pending",
    totalAmount: 599.00,
    orderDate: ISODate("2026-11-12T09:00:00Z")
  },
  {
    orderId: 1002,
    customerId: 2,
    status: "Processing",
    totalAmount: 398.00,
    orderDate: ISODate("2026-11-15T11:30:00Z")
  },
  {
    orderId: 1003,
    customerId: 3,
    status: "Pending",
    totalAmount: 899.00,
    orderDate: ISODate("2026-11-10T08:15:00Z")
  },
  {
    orderId: 1004,
    customerId: 1,
    status: "Shipped",
    totalAmount: 1198.00,
    orderDate: ISODate("2026-11-16T14:20:00Z")
  },
  {
    orderId: 1005,
    customerId: 2,
    status: "Completed",
    totalAmount: 199.00,
    orderDate: ISODate("2026-11-17T10:10:00Z")
  }
]);

// A MongoDB view is a read-only aggregation pipeline over a source collection.
// This view exposes order counts and total value grouped by status.
db.createView(
  "order_status_counts",
  "orders",
  [
    {
      $group: {
        _id: "$status",
        orderCount: { $sum: 1 },
        totalOrderValue: { $sum: "$totalAmount" }
      }
    },
    {
      $project: {
        _id: 0,
        orderStatus: "$_id",
        orderCount: 1,
        totalOrderValue: { $round: ["$totalOrderValue", 2] }
      }
    },
    { $sort: { orderStatus: 1 } }
  ]
);

// Verify the view.
print("Order status summary:");
db.order_status_counts.find().forEach(printjson);

// Show the view definition.
print("View definition:");
printjson(db.getCollectionInfos({ name: "order_status_counts" }));
