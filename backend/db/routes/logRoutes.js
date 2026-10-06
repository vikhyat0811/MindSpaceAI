const express = require("express");

const ApplicationLog = require("../models/ApplicationLog");

const router = express.Router();


// CREATE LOG
router.post("/", async (req, res) => {
    try {
        const {
            userId,
            sessionId,
            actionType,
            deviceName,
            trigger,
            status
        } = req.body;

        const log = await ApplicationLog.create({
            userId,
            sessionId,
            actionType,
            deviceName,
            trigger,
            status
        });

        res.status(201).json({
            success: true,
            log
        });

    } catch (error) {
        res.status(500).json({
            success: false,
            message: error.message
        });
    }
});


// GET LOGS FOR SESSION
router.get("/session/:sessionId", async (req, res) => {
    try {
        const logs = await ApplicationLog.find({
            sessionId: req.params.sessionId
        })
        .populate("userId", "name email")
        .populate("sessionId");

        res.json({
            success: true,
            logs
        });

    } catch (error) {
        res.status(500).json({
            success: false,
            message: error.message
        });
    }
});


module.exports = router;