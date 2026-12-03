"""Application logs collection definition."""

COLLECTION = "application_logs"

FIELDS = {
    "userId": "ObjectId -> users._id, required, indexed",
    "sessionId": "ObjectId -> sessions._id, required, indexed",
    "actionType": "string, required",
    "deviceName": "string or null, default null",
    "trigger": "string or null, default null",
    "status": "success | failed | pending; default pending",
    "details": "object, optional execution/result metadata",
    "timestamp": "datetime, default now, indexed",
}
