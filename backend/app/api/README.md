# MindSpaceAI API Module

The API layer connects FastAPI routes to EEG inference, temporal processing,
MongoDB persistence, the Digital Twin, and the software Virtual Environment.

## Authentication

`POST /api/auth/register` and `POST /api/auth/login` return signed bearer
tokens. Protected routes require `Authorization: Bearer <token>`. The
authenticated user's identity is taken from the token. Set `SECRET_KEY` in
`backend/.env` to a unique value of at least 32 bytes.

Create an active session with `POST /api/database/sessions` using a JSON body
such as `{"session_id":"android-recording-1"}`. Use the response MongoDB
`_id` in EEG, temporal, and Digital Twin action requests.

## EEG

- `POST /api/eeg/predict`: one exact `[20][1000]` numeric window, 250 Hz.
- `POST /api/eeg/upload?file_name=...&session_id=...`: raw file bytes for EDF,
  BDF, or numeric CSV upload, maximum 64 MiB.

EDF/BDF files must contain the 20 expected model channels at 250 Hz. Numeric
CSV must contain the 20 channels in rows or columns, in the order listed in
`app/ai/preprocessing.py`, without a header, and with samples in the model's
expected units. The upload route predicts the first 1000 samples for the
single-window summary, persists the record, and sends the full recording
through the session's temporal engine. Its response includes every completed
window prediction in chronological order (`window_predictions`), a dominant
label for each 6-second signal block (`intent_sequence`), and separate
stabilized `intent_events`. Windows are 1000 samples (4 seconds) with a
500-sample (2 second) step. Each window votes in the block containing its
midpoint. Adjacent blocks can repeat labels, such as `LEFT → LEFT → RIGHT`.
This is an ordered sequence over time, not simultaneous intents. Each block
also includes `block_confidences`: the mean model confidence among windows
that voted for that block's winning label. This list aligns with
`intent_sequence` and gates the context-aware workflow.

## Temporal Engine

- `POST /api/temporal/process`: channel-first `[20][N]` chunks with an active
  `session_id`; `eeg_record_id` enables persisted intent events. The response
  contains chronological `window_predictions`, newly completed block labels
  in `intent_sequence`, the stream-to-date labels in
  `complete_intent_sequence`, aligned `block_confidences`, and `intent_events`.
  Set `end_of_stream: true`
  to emit the final partial six-second block and process the whole sequence
  through the device workflow.
- `POST /api/temporal/reset`: authenticated JSON body with the active
  `session_id` to reset only that user's temporal engine.

Engines are held in process memory and keyed by authenticated user and session.

## Digital Twin and Virtual Environment

- `GET /api/digital-twin`
- `GET /api/digital-twin/devices/{device_id}`
- `POST /api/digital-twin/actions`
- `GET /api/virtual-environment`
- `POST /api/virtual-environment/selection/clear`
- `GET /api/virtual-environment/device-catalog`
- `POST /api/virtual-environment/devices`
- `DELETE /api/virtual-environment/devices/{device_id}`
- `POST /api/virtual-environment/actions/confirm-sequence`
- `GET /api/virtual-environment/objects/{object_id}`
- `POST /api/virtual-environment/actions`
- `GET/PUT /api/users/me/preferences/agentic-ai`
- `GET/PUT /api/users/me/preferences/intent-workflow`
- `POST /api/users/me/preferences/intent-workflow/auto-map`

Digital Twin actions require a confirmed action, active session, persisted
intent event, and a user-configured intent mapping. The tool registry only
allows the supported virtual actions; it is not an AI decision engine.

The Virtual Environment is hydrated from the user's MongoDB Digital Twin, so
both APIs expose one canonical device state. Its action endpoint requires an
authenticated user, an active `session_id`, a supported `TURN_ON`, `TURN_OFF`,
legacy Fan `SET_SPEED`, or configured `SET_PROPERTY` action, and `confirmed: true`.
A `SET_PROPERTY` request includes `property_name` and `property_value`; the backend
accepts only a value configured for that device. It runs the shared simulator,
updates the Digital Twin with compare-and-set, and records the state transition
in `application_logs`. Agent-confirmed actions validated through the Digital
Twin route use the same simulator and persistence path.

Users can add devices with their own name and type; the catalog endpoint still
lists Lamp, Fan, and TV as examples. Devices default to `TURN_ON` and `TURN_OFF`.
Device creation can include `additional_states`, each with a setting `name`,
allowed `options`, and `initial_value`; configured settings persist as current
`properties`, `propertyOptions`, and `propertyLabels`. Devices with settings
also support `SET_PROPERTY`. New devices receive only the extra settings the
user adds. Existing demo Fans with speed settings remain supported. Every saved
device participates in the same Digital Twin persistence, manual controls,
sequence mappings, auto-mapping, and removal flow. The
application imposes no device-count cap; storage remains subject to MongoDB's
document-size limit. Adding a device requires updating the intent mappings
before it can be selected or controlled by EEG sequences.

Virtual Rooms are user-owned environments. `GET/POST /api/virtual-rooms` lists
and creates rooms, `PATCH /api/virtual-rooms/{room_id}` renames an owned room,
and `DELETE /api/virtual-rooms/{room_id}` removes a custom room. The original
default room is retained to preserve existing account state.
Each room has its own device state, selected device, pending action, and intent
mappings. Use its `room_id` query parameter on Virtual Environment, Digital Twin,
and mapping routes, or the `room_id` field on action/temporal requests. EEG file
uploads accept `room_id` as a query parameter. `GET /api/digital-twin/rooms`
lists each room's Digital Twin summary.
The Android app clears the selected device when the user exits a Virtual Room,
and clears stale selection before opening one after an interrupted app session.
Any unconfirmed sequence action is cancelled during that reset. Returning from
the room to its EEG upload screen does not clear the selection.

`POST /api/digital-twin/analyze-room?room_id=...&file_name=...` accepts a raw
video request body for a room walkthrough (MP4, MOV, M4V, AVI, MKV, or WebM;
up to 100 MiB and 120 seconds). It samples at most 60 frames with YOLOE-26n
segmentation and returns suggested device types and confidence values. The
video is written to a temporary file and removed after analysis; the endpoint
does not save detected devices. Users review and edit the list, then submit
approved entries to `POST /api/virtual-environment/devices/import`, which adds
them to that room in one Twin update. New devices need intent mappings before
EEG sequences can control them.

Room analysis requires `ultralytics>=8.4.0`, OpenCV (pulled by Ultralytics),
and the YOLOE checkpoint configured by `ROOM_CV_MODEL_NAME`. The checkpoint
and text encoder may download on first analysis. The pretrained open-vocabulary
model is a prototype detector; users must review suggestions because occlusion,
camera angles, or similar-looking objects can cause misses or false detections.

`GET/PUT /api/users/me/preferences/intent-workflow` reads and saves sequence
mappings. `POST /api/users/me/preferences/intent-workflow/auto-map` assigns
patterns for each user's devices and returns the mapping summary. Selection
patterns are generated on demand and are not limited to the old fixed set.
Configured property choices can be mapped with action keys in the form
`SET_PROPERTY:<property_key>:<option_value>`.
Exact patterns use plus-separated block labels, for example `LEFT+RIGHT`. The upload
route processes a recording's full `intent_sequence`: with no opted device it
tries device selection; with a selected device it checks the remove pattern,
then that device's task patterns. A matched task is persisted as a pending
request and requires explicit confirmation through
`POST /api/virtual-environment/actions/confirm-sequence` before execution.
Fan task options include speed levels 1–3. This workflow uses deterministic
mapping and validation. A deterministic context-aware decision step evaluates
the exact mapped sequence against the requested room's Twin, selected device,
capabilities, current state, pending-action state, and block confidence. It
may select/deselect or create a pending task; low confidence and existing
pending work fail closed. It does not use an external LLM. The confirmation
API remains the only task execution path.
