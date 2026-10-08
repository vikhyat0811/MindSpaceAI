# MindSpaceAI MongoDB Integration

The MongoDB layer is implemented under `app/database/` and is now connected to the FastAPI application without replacing the existing EEG, Temporal Engine, Digital Twin, or Virtual Environment logic.

## Startup

FastAPI attempts to create the required MongoDB indexes during application startup. If MongoDB is temporarily unavailable, the existing non-database APIs still start; check `GET /api/database/health` for the database status.

## Collections

- `users`
- `sessions`
- `eeg_records`
- `analysis_results`
- `digital_twin`
- `application_logs`

## Database endpoints

- `GET /api/database/health`
- `POST /api/database/indexes`
- `POST /api/database/sessions`
- `GET /api/database/sessions/{session_id}`
- `GET /api/database/sessions/by-public-id/{session_id}`
- `GET /api/database/users/{user_id}/sessions`
- `GET /api/database/users/{user_id}/eeg-records`
- `GET /api/database/sessions/{session_id}/analysis`
- `GET /api/database/sessions/{session_id}/logs`
- `GET /api/database/users/{user_id}/digital-twin`

## Existing API persistence

The existing APIs keep their previous behavior. MongoDB persistence is activated when valid database context is supplied:

- EEG prediction: `user_id + session_id` persists an `eeg_records` document and an `analysis_results` document.
- Temporal processing: `user_id + session_id + eeg_record_id` persists emitted intent events as analysis results.
- Digital Twin action: `user_id` persists the current twin state after a successful action; adding `session_id` also writes an application log.

This keeps the current prototype usable while providing a clean path for Android session/auth integration.

## Configuration

Set the following in the local `backend/.env` file:

```env
MONGODB_URI=<your MongoDB URI>
MONGODB_DATABASE=mindspaceai
```

Never commit `.env` or real MongoDB credentials. Use `.env.example` as the template.
