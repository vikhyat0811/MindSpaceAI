"""Digital Twin collection definition."""

COLLECTION = "digital_twin"

FIELDS = {
    "userId": "ObjectId -> users._id, required, unique, indexed",
    "roomImages": "array[string], default []",
    "detectedObjects": "array[mixed], default []",
    "objectStates": "mixed/object, default {}",
    "lastUpdated": "datetime, default now",
}
