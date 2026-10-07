"""Analysis results collection definition."""

COLLECTION = "analysis_results"

FIELDS = {
    "userId": "ObjectId -> users._id, required, indexed",
    "sessionId": "ObjectId -> sessions._id, required, indexed",
    "eegRecordId": "ObjectId -> eeg_records._id, required",
    "predictedIntention": "string, required",
    "confidence": "number, required",
    "extractedFeatures": "mixed/object, default {}",
    "timestamp": "datetime, default now, indexed",
}
