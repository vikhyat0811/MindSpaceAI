# MindSpaceAI MongoDB Integration

The MongoDB repositories are under `app/database/`. FastAPI creates the
required indexes during startup. If MongoDB is unavailable, the app still
starts and reports its database status from `GET /api/database/health`.

## Authentication and sessions

Register with `POST /api/auth/register` or log in with `POST /api/auth/login`.
Both return a bearer token. Set `Authorization: Bearer <access_token>` on
protected requests. Configure `SECRET_KEY` with at least 32 random bytes in
`backend/.env`; authentication endpoints return an error if it is absent.

Create a session with `POST /api/database/sessions` and a JSON body containing
`session_id`, a client-generated unique label. Use the returned MongoDB `_id`
as `session_id` for EEG, temporal, and action requests. The backend associates
the session with the authenticated user.

## Collections

- `users`
- `sessions`
- `eeg_records`
- `analysis_results`
- `digital_twin`
- `digital_twin_rooms` (one Twin document per user and Virtual Room)
- `application_logs`

## Database endpoints

- `GET /api/database/health` (public connectivity status)
- `POST /api/database/sessions` (authenticated)
- `GET /api/database/sessions/{session_id}` (authenticated, owned session)
- `GET /api/database/sessions/by-public-id/{session_id}` (authenticated, owned session)
- `GET /api/database/users/{user_id}/sessions` (own user only)
- `GET /api/database/users/{user_id}/eeg-records` (own user only)
- `GET /api/database/sessions/{session_id}/analysis` (owned session only)
- `GET /api/database/sessions/{session_id}/logs` (owned session only)
- `GET /api/database/users/{user_id}/digital-twin` (own user only)

Digital Twin state is initialized from the software demo environment on the
first authenticated read, then persisted per room. Existing single-room state
is copied lazily from `digital_twin` into the default room; the old document is
retained. Device updates use a compare-and-set on the previous state to detect
concurrent changes. The per-room collection has a unique `(userId, roomId)` index.

The Virtual Environment uses that same Digital Twin state as its source of
truth. It hydrates a request-local simulator for each read/action; confirmed
actions update the Digital Twin and store `lastExecution`, while
`application_logs.details` records the state transition and result. Simulator
state is not held in a process-global cache.

Temporal engines are held in process memory by `(user_id, session_id)`. They
are isolated between sessions within one backend process; a process restart
clears the rolling buffers and intent state.

## Configuration

Copy `backend/.env.example` to `backend/.env`, set the MongoDB URI, and provide
a unique `SECRET_KEY` of at least 32 random bytes. Never commit `.env` or real
credentials.
