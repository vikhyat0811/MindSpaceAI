const express = require("express");

const DigitalTwin = require("../models/DigitalTwin");

const router = express.Router();


// CREATE / UPDATE DIGITAL TWIN
router.post("/", async (req, res) => {
    try {
        const {
            userId,
            roomImages,
            detectedObjects,
            objectStates
        } = req.body;

        const digitalTwin = await DigitalTwin.findOneAndUpdate(
            { userId },

            {
                userId,
                roomImages,
                detectedObjects,
                objectStates,
                lastUpdated: new Date()
            },

            {
                new: true,
                upsert: true
            }
        );

        res.json({
            success: true,
            digitalTwin
        });

    } catch (error) {
        res.status(500).json({
            success: false,
            message: error.message
        });
    }
});


// GET DIGITAL TWIN FOR USER
router.get("/user/:userId", async (req, res) => {
    try {
        const digitalTwin = await DigitalTwin.findOne({
            userId: req.params.userId
        }).populate("userId", "name email");

        res.json({
            success: true,
            digitalTwin
        });

    } catch (error) {
        res.status(500).json({
            success: false,
            message: error.message
        });
    }
});


module.exports = router;