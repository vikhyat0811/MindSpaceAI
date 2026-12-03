"""Digital Twin collection definition."""

COLLECTION = "digital_twin_rooms"

FIELDS = {
    "userId": "ObjectId -> users._id, required, indexed",
    "roomId": "string, required, unique with userId",
    "environmentId": "string, required",
    "environmentName": "string, required",
    "roomImages": "array[string], default []",
    "detectedObjects": "array[mixed], default []",
    "objectStates": "mixed/object, default {}",
    "lastExecution": "object, latest successful virtual action result, optional",
    "lastUpdated": "datetime, default now",
}
