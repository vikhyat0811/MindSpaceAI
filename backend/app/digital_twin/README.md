# MindSpaceAI — Digital Twin

The Digital Twin is the canonical, structured, per-user state of the software
demo room. Its device states are persisted in MongoDB and updated only after a
validated software action succeeds.

## Responsibilities

- Maintain device identifiers, types, supported actions, properties, and state.
- Provide state to Agentic AI and the Android application through authenticated
  API routes.
- Persist the selected device, per-user device inventory, and successful task
  state changes. Mapped EEG tasks require a configured sequence and explicit
  confirmation before execution.
- Share its persisted device state with the Virtual Environment simulator.
- Detect concurrent state changes with compare-and-set updates.

## Current software-only environment

New user rooms are initialized with software fixtures `lamp_01`, `fan_01`, and
`tv_01`. Users can add devices with custom names and types or remove any device
from their own room. Custom devices support simulated ON/OFF state changes;
Fan also supports speed levels 1-3. There is no application-level device-count
cap, though the single MongoDB Digital Twin document is subject to MongoDB's
document-size limit. These are software fixtures, not claims about the user's
physical room. Android renders the user's persisted device inventory in a
two-column room overview that grows vertically as devices are added.

## Action path

Six-second Intent Sequence -> Device Selection or Mapped Task -> User
Confirmation -> Virtual Environment Executor -> Digital Twin State Update
-> MongoDB Action Log -> Android Refresh

The Virtual Environment service is the shared execution boundary for both
intent-driven actions and explicitly confirmed simulator controls. The
Digital Twin remains independent of the EEG model and temporal processing.

## Not implemented

- Camera/VLM perception or room scanning
- Physical-device control
- Contextual Agentic AI reasoning
- A 3D renderer (the Android prototype provides a 2D room view)
