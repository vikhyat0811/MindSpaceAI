# MindSpaceAI Android Application

The app uses Kotlin, Jetpack Compose, Retrofit, and an OkHttp auth interceptor.
Configure the backend URL with `mindspace.backend.url` in root
`local.properties`; the default `http://10.0.2.2:8000/` is for the Android
emulator. A physical device needs a reachable backend host URL.

## Authentication and sessions

Registration and login use `/api/auth/register` and `/api/auth/login`. The
bearer token is encrypted with an AES key held by Android Keystore. After
authentication, the app creates an active backend session and stores its
MongoDB `_id` for session-scoped requests. Logout clears the token and session.

## EEG recordings

The upload screen sends EDF, BDF, or numeric CSV file bytes to
`POST /api/eeg/upload`. Uploads are limited to 64 MiB. EDF/BDF must contain the
20 expected model channels at 250 Hz. CSV must be numeric, have no header, and
place the 20 expected channels on one axis in model order. CSV samples must be
in the units expected by the backend normalization artifact. The backend
returns all model-window predictions, the dominant label for each 6-second
block, persisted stable events, and the device-workflow result.

## Action flow

Users can add any named device type in the Virtual Environment, then edit or
auto-generate sequence mappings for device selection, each device's tasks, and
a dedicated deselection sequence. Custom device types have simulated ON/OFF
controls; Fan also has speed levels. There is no application-level device-count
cap. Additions and removals are saved to the Digital Twin, and the 2D room
layout grows as the inventory grows. New devices need mappings saved before
EEG sequences can select or control them. The EEG upload screen reports a matched
device selection or task. Mapped tasks require explicit confirmation; the
backend then updates the Digital Twin and logs execution. Legacy single-intent
action mappings remain available separately.

## Current prototype boundaries

- Live EEG device integration is not implemented.
- The Agentic AI component currently uses deterministic sequence mappings and
  action validation; contextual AI decision-making is still future work.
- The Virtual Environment screen is a 2D software room simulator. It reads the
  MongoDB-backed Digital Twin as canonical state; confirmed actions are sent
  to the backend, persisted to the Digital Twin, logged, and then refreshed.
- The simulator does not control physical devices and does not provide a 3D
  renderer, camera-based room perception, or contextual AI.
- History screens have not yet been connected to the backend history APIs.
