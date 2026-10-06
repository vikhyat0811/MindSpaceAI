const express = require("express");

const Session = require("../models/Session");
const User = require("../models/User");

const router = express.Router();


// CREATE SESSION
router.post("/", async (req, res) => {
    try {
        const { userId, sessionId } = req.body;

        const user = await User.findById(userId);

        if (!user) {
            return res.status(404).json({
                success: false,
                message: "User does not exist"
            });
        }

        const session = await Session.create({
            userId,
            sessionId
        });

        res.status(201).json({
            success: true,
            session
        });

    } catch (error) {
        res.status(500).json({
            success: false,
            message: error.message
        });
    }
});


// GET USER SESSIONS
router.get("/user/:userId", async (req, res) => {
    try {
        const sessions = await Session.find({
            userId: req.params.userId
        }).populate("userId", "name email");

        res.json({
            success: true,
            sessions
        });

    } catch (error) {
        res.status(500).json({
            success: false,
            message: error.message
        });
    }
});


// GET SINGLE SESSION
router.get("/:id", async (req, res) => {
    try {
        const session = await Session.findById(req.params.id)
            .populate("userId", "name email");

        res.json({
            success: true,
            session
        });

    } catch (error) {
        res.status(500).json({
            success: false,
            message: error.message
        });
    }
});


module.exports = router;