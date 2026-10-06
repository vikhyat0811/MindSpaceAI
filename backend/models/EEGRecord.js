const mongoose = require("mongoose");

const eegRecordSchema = new mongoose.Schema(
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

        fileName: {
            type: String,
            required: true
        },

        recordingDate: {
            type: Date,
            default: Date.now,
            index: true
        },

        status: {
            type: String,
            enum: ["uploaded", "processing", "processed", "failed"],
            default: "uploaded"
        },

        prediction: {
            type: String,
            default: null
        },

        confidence: {
            type: Number,
            default: null
        }
    },
    {
        collection: "eeg_records",
        timestamps: true
    }
);

module.exports = mongoose.model("EEGRecord", eegRecordSchema);