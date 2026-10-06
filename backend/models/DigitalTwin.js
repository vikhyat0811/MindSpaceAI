const mongoose = require("mongoose");

const digitalTwinSchema = new mongoose.Schema(
    {
        userId: {
            type: mongoose.Schema.Types.ObjectId,
            ref: "User",
            required: true,
            unique: true,
            index: true
        },

        roomImages: {
            type: [String],
            default: []
        },

        detectedObjects: {
            type: [mongoose.Schema.Types.Mixed],
            default: []
        },

        objectStates: {
            type: mongoose.Schema.Types.Mixed,
            default: {}
        },

        lastUpdated: {
            type: Date,
            default: Date.now
        }
    },
    {
        collection: "digital_twin"
    }
);

module.exports = mongoose.model("DigitalTwin", digitalTwinSchema);