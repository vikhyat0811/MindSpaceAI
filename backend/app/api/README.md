# MindSpaceAI API Module

The API layer exposes the already implemented backend modules through FastAPI.

## Routes

### EEG
- `POST /api/eeg/predict`

One exact EEGNeX model window: 20 channels × 1000 samples at 250 Hz.

### Temporal Engine
- `POST /api/temporal/process`
- `POST /api/temporal/reset`

Accepts continuous channel-first EEG chunks `[20][N]`. The existing Temporal Engine owns buffering, 1000-sample windows, 250-sample steps, confidence handling, smoothing and intent state transitions.

The current API uses one process-local TemporalEngine instance. Session-scoped engines belong to the later session/integration layer.

### Digital Twin
- `GET /api/digital-twin`
- `GET /api/digital-twin/devices/{device_id}`
- `POST /api/digital-twin/actions`

Only `TURN_ON` and `TURN_OFF` are exposed through the current `ActionRequest` contract. The backend Digital Twin also supports `SET_SPEED`, but the existing API `ActionType` schema does not currently define `SET_SPEED`; this is intentionally not silently remapped.

Actions require `confirmed=true`.

### Virtual Environment
- `GET /api/virtual-environment`
- `GET /api/virtual-environment/objects/{object_id}`
- `POST /api/virtual-environment/actions`

This is the current software-only simulation/execution layer. It is not the final visual renderer.

## Agentic AI
No Agentic AI routes are included yet.
