# MindSpaceAI Project Status

Last updated: 2026-12-01

Read this file first when resuming work. Use `WORK_LOG.md` for the change history
and `Project_Brief.md` for the intended product direction. The brief describes
goals; verify implementation claims against source code.

## Current checkpoint

**Phase one backend foundations, phase two Android/API integration, and the
non-EEG portion of phase-three live integration verification are complete in
the working tree.** No commit was created. Backend and Android compile/API
contract checks passed. The Android app has now been exercised against an
isolated MongoDB Atlas test project and database; EEG upload and action
execution with a real persisted intent event remain unverified.

Sequence-based device inventory, mappings, and task workflow have since been
implemented in the working tree, but were not built or runtime-verified.

## Deployment reminder — MongoDB cluster

Keep local development configured for the isolated test Atlas project and the
`mindspaceai_e2e_test` database. Do not switch the development `.env` to the
main cluster. Once all planned testing is complete and the user is ready to
deploy, remind them to configure the **deployed production backend** with the
main MongoDB cluster/database through deployment secrets, then verify the
production target before release.

## Current authenticated workflow

1. Set MongoDB configuration and a unique `SECRET_KEY` of at least 32 bytes in
   `backend/.env`.
2. Register or log in through `/api/auth/register` or `/api/auth/login`.
3. Android encrypts the bearer token using Android Keystore and sends it with
   protected Retrofit requests.
4. After authentication Android creates an active session. Its MongoDB `_id`
   is sent as `session_id` for session-scoped requests.
5. Add or remove catalog devices in the Virtual Environment. The device list
   and selected device are stored in that user's Digital Twin.
6. Auto-map or edit sequence mappings in the Virtual Environment screen. The
   mapping covers device selection, each device's tasks, and a separate
   deselection pattern; Android displays the generated mapping summary.
7. Upload an EEG recording. The backend returns ordered six-second block
   labels and individual model-window predictions. If no device is selected,
   a matching sequence selects one. With a device selected, a later upload can
   request a mapped task or match the deselection pattern.
8. A mapped task is shown for explicit confirmation. On confirmation, the
   Virtual Environment executes it and the backend updates the Digital Twin
   state and writes an application log. Stable intent events remain separate
   from this sequence-driven workflow.

See [backend API notes](backend/app/api/README.md) for exact input requirements.

## Implemented foundations

- Signed bearer authentication with 24-hour expiry and a 32-byte minimum
  `SECRET_KEY`.
- Authenticated user/session ownership checks for user data, EEG, temporal,
  Digital Twin, and virtual-environment routes.
- A deterministic intent-sequence workflow maps user-configured patterns to
  device selection, per-device ON/OFF, Fan speed 1–3, or deselection. It asks
  the user to confirm mapped tasks; it is not contextual/LLM-based reasoning.
- Temporal engines keyed by authenticated user and session, with isolated
  reset and per-session locking.
- Per-user MongoDB Digital Twin initialization and reads; device state changes
  use compare-and-set on the previous state.
- Request-local Virtual Environment simulation hydrated from each user's
  persisted Digital Twin; confirmed actions use compare-and-set persistence and
  create an application log.
- Users can add/remove Lamp, Fan, and TV catalog devices; the 2D room is
  hydrated from each user's saved device inventory.
- User preferences store device-selection patterns, per-device task patterns,
  and a dedicated deselection pattern. Auto-map returns a generated mapping
  that Android summarizes for review.
- EEG upload sends the complete block sequence through the selection/task/
  deselection workflow. A matched task becomes pending and executes only after
  explicit confirmation; execution updates the Digital Twin and action log.
- Android register/login, encrypted token storage, automatic session creation,
  auth headers, aligned API models, EDF/BDF/CSV upload, user device inventory,
  dynamic room rendering, and sequence mapping controls.

## Recording format constraints

- Upload limit: 64 MiB.
- EDF/BDF: all 20 expected model channels must be identifiable; recording
  sampling rate must be 250 Hz. The backend orders channels to match
  `EXPECTED_CHANNELS` and rejects missing/ambiguous labels.
- CSV: numeric matrix with no header; one axis has 20 channels in model order.
  Values must use the units expected by the normalization artifact.
- Non-250 Hz files are rejected rather than resampled. The training pipeline
  and signal units still need independent verification against representative
  user recordings.
- A fresh temporal upload needs 500 samples beyond the initial 1000-sample
  window for a second window at the 500-sample step. Confidence and state
  thresholds may still yield no stable event.

## Known gaps and constraints

- The Android app does not support live EEG devices yet.
- Contextual Agentic AI decision-making remains unimplemented; current intent
  workflow uses deterministic user-configured sequence mappings and rules.
- The Digital Twin is the canonical Virtual Environment state. Android has a
  2D room view; 3D rendering and room perception are not specified in the
  current brief and remain future product decisions.
- Temporal state is process-local, lost on restart, and not shared between
  multiple workers.
- History screens are not yet connected to the backend history APIs.
- EEG upload/inference, sequence-driven device selection, task confirmation,
  and EEG-triggered actions remain unverified without a representative
  recording. Device add/remove and mapping paths have not been exercised
  against the live test database.
- The pre-existing full test suite was not run. The focused new contract tests
  passed; the old health test mismatch and TestClient dependency gap remain.

## Verification checkpoint

- Python AST parsing succeeded for 65 backend Python files.
- Importing `app.main` from `backend/` succeeded and registered 31 routes;
  OpenAPI generated 26 paths.
- Focused backend API/CSV contract tests: **6 passed**.
- Android `:app:compileDebugKotlin`: **BUILD SUCCESSFUL**. Gradle downloaded
  uncached dependencies after permission was granted. The final compile had no
  Kotlin warnings.
- `git diff --check` reported no whitespace errors; Git displayed expected
  line-ending conversion warnings for some edited files.
- No MongoDB connection or database data operation was performed.

## Remaining live integration work

1. Run one confirmed Virtual Environment action against the test database and
   confirm the Digital Twin state and action log stay synchronized.
2. Verify CSV upload against a known 20-channel, 250 Hz sample recording.
3. Verify EDF and BDF parsing against representative files, checking actual
   channel labels and physical units before trusting model output.
4. Trace a persisted stable intent event through user confirmation, the Digital
   Twin compare-and-set state update, and action log.
5. Connect history UI and add lifecycle handling for session completion and
   temporal-engine cleanup.

## Sliding-window prediction sequence checkpoint (2026-12-01)

- Backend EEG upload and temporal-process responses include every completed
  model window's label, confidence/probabilities, index, and sample/time bounds
  in chronological order.
- Window step is now 500 samples (2 seconds), giving 50% overlap for 1000
  sample windows.
- The backend aggregates window predictions into six-second signal blocks by
  window midpoint and returns each block's majority label. Adjacent blocks may
  repeat a label; chunked streams can request finalization of the last partial
  block with `end_of_stream`.
- Android displays the ordered block labels separately from raw window
  predictions and stable action-review events.
- Stable temporal events remain separate and continue to gate action review.
- The implementation is not runtime-verified. A representative EEG
  recording is still needed to inspect classifier output and temporal behavior.

## Live integration checkpoint (2026-11-30)

- MongoDB Atlas connectivity was verified against `mindspaceai_e2e_test` with
  a read-only ping; the backend reported connected.
- The FastAPI health endpoint returned healthy/connected from the developer
  computer and a physical Android phone on the same Wi-Fi network.
- Android account authentication completed, and Atlas showed one test user,
  one active session, and one initialized Digital Twin.
- The Android Digital Twin screen loaded the persisted demo devices.
- A `LEFT -> TURN_ON -> Lamp` preference was saved and remained selected after
  leaving and reopening the Action Suggestion screen.
- No EEG recording was available. EEG inference/upload, persisted intent-event
  generation, and confirmed action execution / Digital Twin state transition
  have not been tested end to end. No action was executed during this check.
- The Atlas test project/cluster was selected by the developer while setting
  up the environment; the local ping itself confirms connectivity and database
  name, not Atlas project identity.

## Virtual Environment implementation checkpoint (2026-11-30)

- Replaced process-local simulator state with a request-local simulator
  hydrated from each user's persisted Digital Twin.
- EEG-confirmed Digital Twin actions and manually confirmed simulator actions
  now use the same Virtual Environment executor and persistence path.
- Simulator actions require an authenticated user, active session, supported
  action, and explicit confirmation. State changes use compare-and-set.
- Successful actions store `lastExecution` with the Twin and add an
  `application_logs` record with transition details.
- Android now displays a 2D top-down room overview, sends the exact ON/OFF
  action selected, asks for confirmation, and refreshes the state on success.
- Python syntax parsing, `git diff --check`, and Android Kotlin compilation
  succeeded. No Virtual Environment action was executed during implementation;
  live action persistence has not been exercised against Atlas.

Before continuing, inspect `git status --short` and preserve the pre-existing
local changes listed in `WORK_LOG.md`.

## Non-EEG verification checkpoint (2026-12-01)

- Focused backend suite: **31 passed** across intent workflow, Virtual Environment, Digital Twin, agent, temporal engine, API/CSV contracts, and temporal-engine unit coverage.
- The tests used synthetic intent labels and mocked persistence. The suite did not run `test_db.py`, the database-dependent health test, or real model inference; no Atlas database reads or writes were performed.
- Two upstream FutureWarnings remain from Braindecode/MNE using the deprecated `standard_1020` montage name.
- Android `:app:compileDebugKotlin` completed successfully offline. Gradle reported the Kotlin compile task as `UP-TO-DATE`, so this confirms the current build cache/task state rather than forcing recompilation.
- A representative EDF/BDF/CSV recording is still required to verify real preprocessing/model output and EEG-triggered behavior. Live persistence of a confirmed action against Atlas also remains unverified.

## User-defined virtual device checkpoint (2026-12-01)

- Android now accepts a device display name and a free-form device type instead of limiting creation to the Lamp/Fan/TV picker.
- The backend normalizes the type into a safe device-ID slug and persists each device in the user's Digital Twin. It enforces no application-level device-count cap; MongoDB's document-size ceiling remains a platform limit.
- Custom device types receive simulated TURN_ON/TURN_OFF actions and use the same confirmation, Virtual Environment executor, compare-and-set Digital Twin update, and action-log path as built-in devices. Fan retains its specialized speed levels.
- Added devices appear in the 2D room and in the mapping editor. The room layout expands vertically to avoid the previous fixed-grid overlap. EEG control requires auto-mapping or saving mappings that include the newly added device.
- Automatic device-selection patterns are generated on demand; the old fixed 62-pattern ceiling was removed. Sequence schema accepts longer valid LEFT/RIGHT patterns.
- Focused backend tests: **35 passed** (two upstream Braindecode/MNE montage deprecation warnings). Coverage includes adding a custom device, executing its ON action through mocked Digital Twin persistence, and auto-mapping 70 devices without a database connection.
- Android `:app:compileDebugKotlin`: **BUILD SUCCESSFUL**, with Kotlin compilation executed for the modified screen.
- No Atlas operations or database writes were performed. The user-defined device flow has not yet been manually exercised in the running Android app.

## Android visual redesign checkpoint (2026-12-01)

- Replaced the saturated purple/blue theme with a warm-neutral canvas, evergreen primary actions, restrained sage/terracotta status colors, and a consistent typography hierarchy.
- Refined shared screen headers, outlined low-elevation surfaces, status indicators, buttons, and reusable empty/metric states.
- Redesigned welcome, sign-in, workspace dashboard, Digital Twin, room analysis/readiness, action review/execution, history, and session-detail presentation while preserving existing navigation, repository calls, event handlers, and state flow.
- EEG and Virtual Environment screens use the shared styling; the room overview uses typographic device marks instead of emoji and a responsive two-column layout that grows vertically.
- Verification: offline `:app:compileDebugKotlin` and `:app:assembleDebug` succeeded; `git diff --check` reported no whitespace errors. No backend, API, model, authentication, database, or app-workflow logic was changed for this visual pass.
- A live device screenshot review remains to be done after installing the updated build.

## Multi-room Virtual Rooms and Digital Twins (2026-12-02)

- Added room-scoped Digital Twin persistence in a new `digital_twin_rooms`
  collection with a unique `(userId, roomId)` index. Existing single-room Twin
  documents are copied lazily into `room_default` and retained in the old
  collection; no Atlas data was accessed or changed during implementation.
- Added authenticated room list/create/delete APIs and per-room Twin summaries.
  Each Twin now owns its devices, selected device, pending action, intent
  mappings, and simulator state. The original default room cannot be deleted;
  custom rooms may be removed. There is no application-level room or device cap.
- Passed room scope through Virtual Environment actions, intent mappings,
  uploaded EEG workflow execution, temporal end-of-stream processing, and
  Digital Twin actions.
- Android dashboard now opens Virtual Rooms, Digital Twins, and Session
  History. EEG upload is available from inside an opened Virtual Room, so its
  intent workflow acts on that room. Users can create/open/delete custom rooms
  and open each room's Twin. The active room is saved locally and cleared on
  sign-in/sign-out.
- Backend syntax compilation succeeded, and importing FastAPI registered the
  new room routes. Focused backend verification passed: 27 tests covering API
  contracts, room-scoped intent selection, legacy migration with mocked
  persistence, Virtual Environment behavior, and workflow mappings. No Atlas
  data was accessed. Android compilation remains unverified: the wrapper could
  not access its Gradle cache lock, and direct offline Gradle configuration
  lacks cached Android/Kotlin artifacts.
- Remaining verification: restore Gradle dependency-cache access and compile
  Android, then review the room-library UI on a phone. Do not switch to the main
  Atlas cluster until the existing testing/deployment checkpoint is complete.

## Digital Twin room video analysis prototype (2026-12-02)

- Replaced the Twin's old analysis action with **Analyze your room**. The scan
  screen can record through the system camera app or select a video using the
  Android media picker; the app does not request broad camera or media access.
- Added an authenticated room-scoped video endpoint. It limits videos to 100
  MiB and 120 seconds, samples at most 60 frames, and deletes the temporary
  upload after analysis. Raw video and detections are not persisted by the scan
  endpoint.
- Added lazy YOLOE-26n-seg initialization with configurable model name and
  appliance prompts. Suggestions are grouped by device type and maximum
  simultaneous count. Users can edit, remove, or add candidates; only a
  separate confirmation imports selected devices atomically into that room's
  Twin. The UI explains that intent mappings need review after import.
- Added mocked tests for detection aggregation and user-approved device import.
  Verification: Python syntax compilation succeeded and 24 focused backend
  tests passed. No model weights or text encoder were downloaded, no real video
  was processed, and no Atlas data was accessed.
- Android build remains unverified because the local Gradle cache is missing
  required Android/Kotlin artifacts. The scan flow still needs a successful
  Kotlin compile and manual camera/video-picker review before APK release.

## Digital Twin room-list scan entry point (2026-12-02)

- Added one **Analyze a new room** button fixed at the bottom of the Digital
  Twins overview. Each activation creates a uniquely named `Scanned Room N`
  before opening the scanner; it never reuses an existing room.
- Passed the newly created room ID explicitly to analysis and confirmed-device
  import. Scan back/completion returns to the Digital Twins overview. No
  backend persistence behavior changed.

## Remaining work to resume (2026-12-02)

1. Build the latest Android changes and walk through room creation, scan,
   review/import, and per-room navigation on a physical phone. The newest scan
   and create-new-room UI changes have not been compiled yet.
2. When representative CSV, EDF, and BDF recordings are available, verify
   channel labels/order, sampling rate, signal units, preprocessing/model
   compatibility, sliding windows, six-second intent blocks, and predictions.
3. Exercise the full EEG-to-action flow using the test Atlas database: device
   selection/deselection, mapped task, explicit confirmation, per-room Twin
   state update, and application log.
4. Verify room isolation and add/remove/custom-device/mapping behavior against
   the test database; confirm operations in one room do not affect another.
5. Design and implement context-aware Agentic AI. Current execution uses
   deterministic user-configured intent mappings and rules, without broader
   room/user/activity context. Define safety, explainability, and confirmation
   behavior and test it before enabling device actions.
6. Run the YOLOE room scanner on real walkthrough videos. Check supported
   formats, detection misses/false positives, latency, and device coverage.
   Review licensing before any production deployment; no weights or real video
   have been used so far.
7. Connect History to backend history APIs and finish session completion and
   temporal-engine cleanup.
8. Decide whether temporal state must survive backend restarts or be shared
   between workers; it is currently process-local.
9. Run the full backend test suite and address old test/dependency gaps. Focused
   backend subsets have passed, but the complete suite remains unverified.
10. Keep development on the Atlas test database. After testing is complete,
    configure and verify the main Atlas cluster in deployed-backend secrets,
    use a deployment URL instead of a developer LAN IP, and build/sign a
    release APK.

Current reminder: wait for representative EEG recordings before claiming
real-input inference and EEG-triggered action execution are verified.
