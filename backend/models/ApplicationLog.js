const mongoose = require("mongoose");

const applicationLogSchema = new mongoose.Schema(
    {
        userId: {
            type: mongoose.Schema.Types.ObjectId,
            ref: "User",
            required: true,
            index: true
        },

        sessionId: {
            type: mongoose.Schema.Types.ObjectId,
            ref: "Session",
            required: true,
            index: true
        },

        actionType: {
            type: String,
            required: true
        },

        deviceName: {
            type: String,
            default: null
        },

        trigger: {
            type: String,
            default: null
        },

        status: {
            type: String,
            enum: ["success", "failed", "pending"],
            default: "pending"
        },

        timestamp: {
            type: Date,
            default: Date.now,
            index: true
        }
    },
    {
        collection: "application_logs"
    }
);

module.exports = mongoose.model("ApplicationLog", applicationLogSchema);