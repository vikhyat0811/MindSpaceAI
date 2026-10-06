const mongoose = require("mongoose");

const analysisResultSchema = new mongoose.Schema(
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

        eegRecordId: {
            type: mongoose.Schema.Types.ObjectId,
            ref: "EEGRecord",
            required: true
        },

        predictedIntention: {
            type: String,
            required: true
        },

        confidence: {
            type: Number,
            required: true
        },

        extractedFeatures: {
            type: mongoose.Schema.Types.Mixed,
            default: {}
        },

        timestamp: {
            type: Date,
            default: Date.now,
            index: true
        }
    },
    {
        collection: "analysis_results"
    }
);

module.exports = mongoose.model("AnalysisResult", analysisResultSchema);