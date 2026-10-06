require("dotenv").config();

const express = require("express");
const cors = require("cors");

const connectDB = require("./config/db");

const userRoutes = require("./routes/userRoutes");
const sessionRoutes = require("./routes/sessionRoutes");
const eegRoutes = require("./routes/eegRoutes");
const analysisRoutes = require("./routes/analysisRoutes");
const logRoutes = require("./routes/logRoutes");
const digitalTwinRoutes = require("./routes/digitalTwinRoutes");

const app = express();

connectDB();

app.use(cors());
app.use(express.json());

app.get("/", (req, res) => {
    res.json({
        success: true,
        message: "MindspaceAI API is running"
    });
});

app.use("/api/users", userRoutes);
app.use("/api/sessions", sessionRoutes);
app.use("/api/eeg", eegRoutes);
app.use("/api/analysis", analysisRoutes);
app.use("/api/logs", logRoutes);
app.use("/api/digital-twin", digitalTwinRoutes);

const PORT = process.env.PORT || 5000;

app.listen(PORT, () => {
    console.log(`MindspaceAI server running on port ${PORT}`);
});