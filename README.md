# MindSpaceAI

MindSpaceAI is an Android and FastAPI prototype for EEG-based control of a simulated, multi-room environment. It processes uploaded motor-imagery recordings, converts LEFT/RIGHT predictions into an ordered intent sequence, and uses that sequence to select virtual devices or propose mapped tasks.

> **Prototype boundary:** MindSpaceAI does not connect to a live EEG headset or physical smart-home devices. Agentic decisions are deterministic and mapping-constrained; they do not use an LLM. State-changing tasks require explicit user confirmation.

## How it works

1. A user signs in to the Android app and opens or creates a Virtual Room.
2. The user uploads an EEG recording in CSV, EDF, or BDF format.
3. FastAPI validates and parses the recording. The EEGNeX model predicts LEFT or RIGHT for overlapping windows.
4. The Temporal Engine groups window predictions into chronological six-second blocks. It preserves repeated labels and reports confidence aligned with each block.
5. The context-aware decision layer evaluates the sequence against that room's Digital Twin: its selected device, configured intent mappings, device state and supported actions, pending tasks, and block confidence.
6. The workflow may select or deselect a device, return no action/clarification/rejection, or create a pending task. A task is simulated only after the user confirms it.
7. The Virtual Environment updates the room's Digital Twin in MongoDB and records a successful simulated action in the application log. Android can then refresh the room view.

The scanner can also analyze a user-provided room video with YOLOE and return device suggestions. The user reviews the suggestions before importing them into a newly created room; unconfirmed detections are not saved as devices.

New devices start with ON/OFF power states. When adding a device, users can
optionally define extra settings (for example, speed, mode, or temperature),
their allowed values, and an initial value. Current values appear in the room
overview and device details, can be changed with confirmation, and can be mapped
to EEG intent sequences. These values are simulated and saved with the room's
Digital Twin.

## Architecture

| Layer | Main responsibilities |
| --- | --- |
| Android (`frontend/`) | Kotlin/Jetpack Compose UI, authentication, room management, EEG/video upload, mapping, review, and task confirmation. Retrofit/OkHttp communicates with FastAPI. |
| API and services (`backend/app/api/`, `backend/app/`) | Authentication and ownership checks, EEG parsing/inference, temporal processing, room-scoped decisions, simulator actions, and room-video analysis. |
| Persistence (`backend/app/database/`) | MongoDB users, sessions, EEG/analysis metadata, room Digital Twins, and application logs. |

### EEG input contract

- 20 expected channels in the model's declared channel order
- 250 Hz sampling rate
- 1,000 samples per model window (4 seconds), with a 500-sample (2-second) step
- Runtime normalization uses saved training mean and standard deviation values
- Temporal output uses ordered six-second blocks; this is a software prototype and should be validated against representative recordings

### Agentic decision boundary

The current decision layer is a deterministic context-aware evaluator. It checks the requested room's Twin, selection/task/remove mappings, device capabilities and virtual state, pending-action status, and confidence for each intent block. It does not invent unmapped actions, and it cannot execute device actions directly. A task stays pending until explicit confirmation passes through the existing Virtual Environment safeguards.

## Repository layout

```text
backend/       FastAPI service, EEG model pipeline, temporal engine, persistence, tests
frontend/      Android application
RUNNING_THE_APP.md  Teammate setup and run instructions
backend/app/api/README.md  API details and input contracts
AGENTIC_AI_DECISION_SPEC.md  Decision-layer policy and scenarios
MindSpaceAI.docx  Detailed project workflow and mentor briefing
```

## Getting started

Follow **[RUNNING_THE_APP.md](RUNNING_THE_APP.md)** for MongoDB development setup, backend environment configuration, Android Studio setup, LAN networking, APK build/install instructions, EEG file requirements, and troubleshooting. Keep local credentials in ignored environment/configuration files; never commit `.env`, EEG recordings, or personal Atlas credentials.

The API guide is at **[backend/app/api/README.md](backend/app/api/README.md)**. During development, FastAPI serves interactive documentation at `/docs`.

## Current validation limits

- The team has verified generated demonstration EDF files through device selection and task execution; recordings from a representative evaluation set are still needed to assess model accuracy and generalization.
- The per-block confidence threshold needs calibration against suitable recordings.
- Room-video detection quality needs evaluation on real walkthrough videos; first use may download model assets.
- The Android build and full API test collection may require local SDK/Gradle setup and the documented development dependencies.
- Deployment must use HTTPS, protected production secrets, and the production MongoDB cluster only after test validation is complete.
