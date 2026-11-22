/*
Day 8 Assignment - MongoDB Multi-Document Funds Transfer
Platform: MongoDB 8.0, Node.js and the official mongodb driver

Install:
    npm install mongodb

Run:
    set MONGODB_URI=mongodb://127.0.0.1:27017/?replicaSet=rs0
    node transaction.js

MongoDB multi-document transactions require a replica set or a sharded cluster.
A standalone MongoDB server does not support multi-document transactions.
Use Decimal128 for monetary values to avoid JavaScript floating-point rounding.
*/

const { MongoClient, Decimal128 } = require("mongodb");

const uri =
  process.env.MONGODB_URI ||
  "mongodb://127.0.0.1:27017/?replicaSet=rs0";

const client = new MongoClient(uri);
const databaseName = "bank_funds_transfer";
const sourceAccountId = "1001";
const destinationAccountId = "1002";
const transferAmount = Decimal128.fromString("1500.00");
const transferAmountCents = 150000n;

function toCents(decimal128Value) {
  const value = decimal128Value.toString();
  const [whole, fraction = ""] = value.split(".");
  return BigInt(whole) * 100n + BigInt((fraction + "00").slice(0, 2));
}

async function transferFunds() {
  try {
    await client.connect();

    const db = client.db(databaseName);
    const accounts = db.collection("accounts");
    const transactions = db.collection("transactions");

    const session = client.startSession();

    try {
      await session.withTransaction(
        async () => {
          const source = await accounts.findOne(
            { _id: sourceAccountId },
            { session }
          );

          const destination = await accounts.findOne(
            { _id: destinationAccountId },
            { session }
          );

          if (!source) {
            throw new Error("Source account does not exist.");
          }

          if (!destination) {
            throw new Error("Destination account does not exist.");
          }

          if (source.status !== "ACTIVE") {
            throw new Error("Source account is not active.");
          }

          if (destination.status !== "ACTIVE") {
            throw new Error("Destination account is not active.");
          }

          if (sourceAccountId === destinationAccountId) {
            throw new Error("Source and destination must be different.");
          }

          if (toCents(source.balance) < transferAmountCents) {
            throw new Error("Insufficient balance.");
          }

          const reference = `TRF-${Date.now()}`;
          const now = new Date();

          // Conditional debit protects against a balance becoming insufficient.
          const debitResult = await accounts.updateOne(
            {
              _id: sourceAccountId,
              status: "ACTIVE",
              balance: { $gte: transferAmount }
            },
            { $inc: { balance: Decimal128.fromString("-1500.00") } },
            { session }
          );

          if (debitResult.modifiedCount !== 1) {
            throw new Error("Debit failed; transfer cancelled.");
          }

          const creditResult = await accounts.updateOne(
            { _id: destinationAccountId, status: "ACTIVE" },
            { $inc: { balance: transferAmount } },
            { session }
          );

          if (creditResult.modifiedCount !== 1) {
            throw new Error("Credit failed; transfer cancelled.");
          }

          await transactions.insertMany(
            [
              {
                reference,
                accountId: sourceAccountId,
                type: "DEBIT",
                amount: transferAmount,
                description: "Funds transfer debit",
                createdAt: now
              },
              {
                reference,
                accountId: destinationAccountId,
                type: "CREDIT",
                amount: transferAmount,
                description: "Funds transfer credit",
                createdAt: now
              }
            ],
            { session }
          );

          console.log(`Transfer ${reference} completed inside transaction.`);
        },
        {
          readConcern: { level: "snapshot" },
          writeConcern: { w: "majority" },
          readPreference: "primary"
        }
      );

      console.log("SUCCESS: MongoDB transaction committed.");
    } finally {
      await session.endSession();
    }

    const finalAccounts = await accounts
      .find({ _id: { $in: [sourceAccountId, destinationAccountId] } })
      .toArray();

    console.log("Final account balances:");
    for (const account of finalAccounts) {
      console.log(
        `${account._id} | ${account.accountHolder} | ${account.balance.toString()} | ${account.status}`
      );
    }
  } catch (error) {
    console.error("TRANSFER FAILED:", error.message);
    console.error("The transaction was aborted; partial transfer changes were not committed.");
    process.exitCode = 1;
  } finally {
    await client.close();
  }
}

transferFunds();
