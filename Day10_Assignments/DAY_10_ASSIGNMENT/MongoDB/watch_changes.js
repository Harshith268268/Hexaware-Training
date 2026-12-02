/*
  Day 10 – MongoDB Change Streams demonstration
  Prerequisite: MongoDB must run as a replica set or sharded cluster.
  Run with mongosh:
    mongosh "mongodb://localhost:27017/?replicaSet=rs0" MongoDB/watch_changes.js
*/

const uri = "mongodb://localhost:27017/?replicaSet=rs0";
const client = new Mongo(uri);

try {
    await client.connect();

    const db = client.db("retail");
    const products = db.collection("products");

    // Ensure a sample document exists before starting the watcher.
    const existing = await products.findOne({ sku: "MOUSE-001" });
    if (!existing) {
        await products.insertOne({
            sku: "MOUSE-001",
            name: "Wireless Mouse",
            costPrice: 400,
            sellingPrice: 550,
            createdAt: new Date()
        });
    }

    print("Watching retail.products for changes. Press Ctrl+C to stop.");

    const changeStream = products.watch([], {
        fullDocument: "updateLookup"
    });

    for await (const change of changeStream) {
        printjson({
            operationType: change.operationType,
            documentKey: change.documentKey,
            fullDocument: change.fullDocument || null,
            updateDescription: change.updateDescription || null,
            clusterTime: change.clusterTime
        });
    }
} catch (error) {
    print("Change Stream error: " + error.message);
    print("Check that MongoDB is running as a replica set and the URI is correct.");
} finally {
    await client.close();
}
