"""EEG records collection definition."""

COLLECTION = "eeg_records"

FIELDS = {
    "userId": "ObjectId -> users._id, required, indexed",
    "sessionId": "ObjectId -> sessions._id, required, indexed",
    "fileName": "string, required",
    "recordingDate": "datetime, default now, indexed",
    "status": "uploaded | processing | processed | failed; default uploaded",
    "prediction": "string or null, default null",
    "confidence": "number or null, default null",
    "createdAt": "datetime, automatic timestamp",
    "updatedAt": "datetime, automatic timestamp",
}
