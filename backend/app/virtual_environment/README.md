# MindSpaceAI — Virtual Environment

## Purpose

The Virtual Environment is the software simulator and execution boundary for
the demo room. MongoDB-backed Digital Twin state is authoritative; a fresh,
request-local simulator is hydrated from that state for reads and actions.
This keeps the visual/simulation contract separate from EEG and temporal
processing while preventing process restarts or multiple workers from creating
divergent room state.

## Current supported environment

The prototype room contains:

- `lamp_01`
- `fan_01`
- `tv_01`

The supported actions are `TURN_ON` and `TURN_OFF`. The backend validates the
object and its supported action, requires an authenticated user, an active
session, and explicit confirmation, then executes the action in the simulator.
It updates the corresponding Digital Twin state using compare-and-set and
records an application log with the state transition details. The latest
execution is also stored with the Digital Twin state.

Agent-triggered actions enter through the Digital Twin action endpoint, which
validates the persisted intent event and the user's mapping before delegating
execution to this Virtual Environment service. User-requested simulator
controls use the Virtual Environment action endpoint and the same executor and
state persistence path, with an explicit confirmation dialog in Android.

## API

- `GET /api/virtual-environment`
- `GET /api/virtual-environment/objects/{object_id}`
- `POST /api/virtual-environment/actions`

The action request requires `action`, `target`, `session_id`, and
`confirmed: true`. Action state is shared with the Digital Twin and persists in
MongoDB. The simulator itself has no independent mutable global state.

## Current product boundary

- This is a 2D software room representation in Android, not a physical-device
  integration or a 3D renderer.
- Room-perception/camera ingestion and contextual AI are not implemented.
- The device set and spatial positions are demo fixtures.
- Virtual actions are manually confirmed or initiated through a separately
  confirmed, persisted EEG intent; no classification directly triggers an
  action.
