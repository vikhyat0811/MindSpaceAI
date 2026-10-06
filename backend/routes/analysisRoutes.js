const express = require("express");

const AnalysisResult = require("../models/AnalysisResult");

const router = express.Router();


// CREATE ANALYSIS RESULT
router.post("/", async (req, res) => {
    try {
        const {
            userId,
            sessionId,
            eegRecordId,
            predictedIntention,
            confidence,
            extractedFeatures
        } = req.body;

        const result = await AnalysisResult.create({
            userId,
            sessionId,
            eegRecordId,
            predictedIntention,
            confidence,
            extractedFeatures
        });

        res.status(201).json({
            success: true,
            result
        });

    } catch (error) {
        res.status(500).json({
            success: false,
            message: error.message
        });
    }
});


// GET ANALYSIS FOR SESSION
router.get("/session/:sessionId", async (req, res) => {
    try {
        const results = await AnalysisResult.find({
            sessionId: req.params.sessionId
        })
        .populate("userId", "name email")
        .populate("sessionId")
        .populate("eegRecordId");

        res.json({
            success: true,
            results
        });

    } catch (error) {
        res.status(500).json({
            success: false,
            message: error.message
        });
    }
});


module.exports = router;