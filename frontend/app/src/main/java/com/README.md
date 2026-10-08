# MindSpaceAI Android Prototype — Complete com.mindspaceai Package

This package is built from the supplied current frontend UI and integrates the currently implemented backend contracts.

## Copy location
Copy the contents of `mindspaceai/` into:
`app/src/main/java/com/mindspaceai/`

## Backend URL
`network/ApiClient.kt` currently points to:
`http://10.194.59.192:8000/`

Physical phone: PC and phone must be on the same network and Uvicorn must run with `--host 0.0.0.0`.
Android Emulator: change BASE_URL to `http://10.0.2.2:8000/`.

## Implemented connections
- GET /health
- POST /api/eeg/predict (contract-ready; requires exact 20x1000 numeric EEG window)
- POST /api/temporal/process (contract-ready; requires continuous 20xN numeric EEG chunk)
- POST /api/temporal/reset
- GET /api/digital-twin
- GET /api/digital-twin/devices/{deviceId}
- POST /api/digital-twin/actions
- GET /api/virtual-environment
- GET /api/virtual-environment/objects/{objectId}
- POST /api/virtual-environment/actions

## Explicit prototype boundaries
- Agentic AI is not implemented yet; the UI labels this as pending and uses explicit confirmation before Digital Twin execution.
- MongoDB persistence is backend-owned; current Android API has no history endpoints, so History remains a clearly labeled prototype screen.
- EDF-to-20x1000-window ingestion is not silently invented. The current EEG backend contract accepts numeric windows, so the file picker is UI-only until the ingestion endpoint is finalized.
- Visual 3D environment and camera/room perception are pending; the Virtual Environment screen reflects the software simulation layer already implemented.
