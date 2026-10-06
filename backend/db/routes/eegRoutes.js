const express = require("express");

const EEGRecord = require("../models/EEGRecord");
const User = require("../models/User");
const Session = require("../models/Session");

const router = express.Router();


// CREATE EEG RECORD
router.post("/", async (req, res) => {
    try {
        const {
            userId,
            sessionId,
            fileName,
            prediction,
            confidence
        } = req.body;

        const user = await User.findById(userId);

        if (!user) {
            return res.status(404).json({
                success: false,
                message: "User not found"
            });
        }

        const session = await Session.findById(sessionId);

        if (!session) {
            return res.status(404).json({
                success: false,
                message: "Session not found"
            });
        }

        const eegRecord = await EEGRecord.create({
            userId,
            sessionId,
            fileName,
            prediction,
            confidence
        });

        res.status(201).json({
            success: true,
            eegRecord
        });

    } catch (error) {
        res.status(500).json({
            success: false,
            message: error.message
        });
    }
});


// GET EEG RECORDS FOR USER
router.get("/user/:userId", async (req, res) => {
    try {
        const records = await EEGRecord.find({
            userId: req.params.userId
        })
        .populate("userId", "name email")
        .populate("sessionId");

        res.json({
            success: true,
            records
        });

    } catch (error) {
        res.status(500).json({
            success: false,
            message: error.message
        });
    }
});


module.exports = router;