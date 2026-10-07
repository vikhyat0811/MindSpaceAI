"""Sessions collection definition."""

COLLECTION = "sessions"

FIELDS = {
    "userId": "ObjectId -> users._id, required, indexed",
    "sessionId": "string, required, unique",
    "startTime": "datetime, default now",
    "endTime": "datetime or null, default null",
    "status": "active | completed | cancelled; default active",
    "createdAt": "datetime, automatic timestamp",
    "updatedAt": "datetime, automatic timestamp",
}
