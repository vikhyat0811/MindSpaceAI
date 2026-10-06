require("dotenv").config();
const mongoose = require("mongoose");

console.log("Testing MongoDB connection...");
console.log("URI loaded:", !!process.env.MONGODB_URI);

mongoose.connect(process.env.MONGODB_URI, {
    serverSelectionTimeoutMS: 10000
})
.then(() => {
    console.log("✅ MongoDB Atlas connection SUCCESS");
    console.log("Host:", mongoose.connection.host);
    console.log("Database:", mongoose.connection.name);
    process.exit(0);
})
.catch((error) => {
    console.log("❌ MongoDB Atlas connection FAILED");
    console.log(error);
    process.exit(1);
});