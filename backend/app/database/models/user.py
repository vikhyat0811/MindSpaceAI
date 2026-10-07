"""Users collection definition."""

COLLECTION = "users"

FIELDS = {
    "name": "string, required, trimmed",
    "email": "string, required, unique, lowercase, trimmed",
    "passwordHash": "string, required",
    "preferences": "mixed/object, default {}",
    "createdAt": "datetime, default now",
}
