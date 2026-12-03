# MindSpaceAI Context-Aware Agent Decision Spec

**Status:** Deterministic context-aware proposal phase implemented in the working tree; production validation remains
**Date:** 3 December 2026
**Scope:** Context gathering, action proposals, safeguards, confirmation, and test scenarios for the Agentic AI layer.

> The first context-aware proposal path is now connected to EEG upload and end-of-stream temporal processing. It is deterministic and uses the authenticated room Twin, configured mappings, selected device, capabilities, state, pending-action state, and per-block confidence. It does not use an external LLM and is not yet validated against real EEG recordings or Atlas-backed action execution.

## 1. Purpose

Define how MindSpaceAI may use EEG intent sequences together with room and device context to recommend a safe virtual action. The decision layer must preserve the existing room-scoped Digital Twin, Virtual Environment executor, and explicit user-confirmation path.

The agent is a proposal planner. It must not execute arbitrary commands, access unrelated users' data, control physical devices, or bypass the backend's validation and confirmation steps.

## 2. Current behavior and integration boundary

Today, `backend/app/agent/intent_workflow.py` joins completed six-second block labels into an exact key such as `LEFT+RIGHT`, then checks configured device-selection, selected-device task, and remove-sequence mappings. A matching task is stored as a pending action. The authenticated user explicitly confirms it through the Virtual Environment API before the simulator runs and the Twin/log are updated.

The Temporal Engine returns an ordered block sequence, per-block confidence, and separate stable intent events. These outputs are not interchangeable. Full recording upload and end-of-stream temporal processing call the sequence workflow; stable events are persisted separately. Missing or low confidence fails closed.

The executor and persistence path already provide valuable enforcement: user/session validation, room-scoped Twin lookup, action capability checks, confirmation, pending-action claiming, and compare-and-set state updates. The new decision layer should plug in before a pending action is created, and continue to use the existing execution boundary.

Relevant current modules:

- `backend/app/agent/intent_workflow.py` - exact sequence mapping and pending-action creation.
- `backend/app/agent/tools.py` - small allowlist abstraction; currently defines TURN_ON and TURN_OFF.
- `backend/app/api/routes_eeg.py` and `backend/app/api/routes_temporal.py` - model/temporal entry points and sequence workflow integration.
- `backend/app/api/routes_virtual_environment.py` - action confirmation and simulator routes.
- `backend/app/virtual_environment/service.py` - current-state validation, simulation, Twin compare-and-set update, and application logging.
- `backend/app/database/repositories/digital_twin.py` - room-scoped Twin and pending-action persistence.

## 3. Decision responsibilities

The context-aware layer may:

1. Interpret an already-produced, ordered intent sequence in the current workflow state.
2. Consider the authenticated user's selected room, selected device, persisted device states, device capabilities, explicit user mappings/preferences, and a bounded recent-action summary.
3. Decide among a device-selection proposal, deselection, a supported task proposal, no action, clarification, or a safety rejection.
4. Return a concise reason for the decision and the checks that passed or failed.

It may not:

- Reinterpret raw EEG or invent a class prediction. The EEG and Temporal layers remain the source of intent labels.
- Treat the ordered sequence as simultaneous LEFT and RIGHT intent.
- Select a device outside the authenticated user's active room.
- Invent an action or target not present in that room's device/action allowlist.
- Use unconfirmed computer-vision detections as persisted devices or as proof of live physical state.
- Assume room occupancy, temperature, time-of-day preferences, or real-device state unless a trusted source has explicitly supplied that data.
- Execute an action directly or skip explicit confirmation.
- Access databases, credentials, files, shell, or arbitrary network endpoints from an LLM/tool call.

## 4. Context contract

The backend constructs a minimal context snapshot. Identity and room ownership are established by authenticated server code; do not trust model-provided identity fields.

### Required context

| Field | Source and rule |
|---|---|
| `room_id` | Server-validated active room requested by the Android workflow. |
| `twin_version` | Version from the room Twin used to build the snapshot; binds proposals to the state they considered. |
| `intent_sequence` | Chronological sequence of completed six-second dominant-label blocks, preserving repeated labels. |
| `intent_confidence` | Per-block confidence or a clearly defined summary derived from model-window predictions. If unavailable, the decision must be treated as having incomplete confidence context. |
| `selected_device_id` | Current selected device in this room, or null. |
| `devices` | Only devices persisted in this room: ID, display name, type, state, supported actions, and relevant properties such as Fan speed. |
| `intent_mappings` | Current user-configured selection, task, and remove mappings for this room. |
| `recent_actions` | Optional bounded summary of recent confirmed actions in the same room, with age and outcome; omit raw private content. |
| `session_id` | Server-validated active session associated with this authenticated user. |

### Context freshness and provenance

- Read the Twin and mappings from the authenticated user's requested room only.
- Include the Twin version and context timestamp. Do not silently use a cached snapshot after the Twin version changes.
- Only confirmed room devices are eligible. CV candidates remain suggestions until explicit import.
- User preferences are constraints/preferences, not authorization to exceed device capabilities or safety policy.
- Do not provide raw EEG arrays, passwords, bearer tokens, Atlas credentials, or unnecessary personally identifying data to a planner/LLM.

### Signal confidence (implemented initial policy)

Each block reports the mean model confidence of overlapping windows whose predicted label won that block's vote. The sequence and confidence list remain index-aligned. The evaluator currently uses 0.65 as a minimum per-block threshold; this prototype default needs calibration against representative recordings before deployment. Missing or low confidence never creates a task proposal.

## 5. Decision output contract

The planner returns a typed proposal. The server validates every returned field independently before saving a pending action.

```json
{
  "decision_id": "server-generated-unique-id",
  "room_id": "server-validated-room-id",
  "twin_version": 23,
  "outcome": "PROPOSE_ACTION",
  "device_id": "lamp_abc123",
  "action": "TURN_ON",
  "value": null,
  "confirmation_required": true,
  "reason_code": "MAPPED_ACTION_DEVICE_OFF",
  "explanation": "The selected lamp is off and this sequence maps to turning it on."
}
```

Allowed outcomes:

- `PROPOSE_SELECTION` - propose/select one eligible device when the workflow has no selected device.
- `PROPOSE_DESELECTION` - propose clearing the current selection through the configured removal intent.
- `PROPOSE_ACTION` - propose one supported action for the selected device.
- `NO_ACTION` - the request already matches current state or does not warrant a change.
- `CLARIFY` - context or sequence is ambiguous; show a question or mapping guidance.
- `REJECT` - policy, authorization, target, capability, freshness, or confidence checks fail.

`decision_id`, room ID, Twin version, session binding, and pending-action state must be generated or checked server-side. The planner cannot choose its own authenticated user. `explanation` is a short user-facing rationale; do not persist hidden chain-of-thought. Persist reason codes and the minimal decision audit needed for debugging.

## 6. Safety contract and invariants

1. **Authentication and ownership:** Every decision and confirmation is tied to the authenticated owner, active session, and room. Reject cross-user and cross-room targets.
2. **Allowed actions only:** The proposed action must be in the selected device's persisted `availableActions` and in the server's action registry. Validate values (for example Fan speed 1-3).
3. **No direct execution:** The planner returns a proposal only. It cannot call the executor or mutate MongoDB.
4. **Confirmation required:** During the prototype, every state-changing task requires explicit user confirmation. A future autonomy mode requires separate product approval and a new safety review.
5. **State-aware no-op:** If the Twin already has the requested state, return `NO_ACTION`; do not issue a duplicate command.
6. **Confidence-aware:** Missing, low, conflicting, or stale intent evidence returns `CLARIFY`, `NO_ACTION`, or `REJECT` according to policy. It must not be rounded up or guessed.
7. **Sequence integrity:** Preserve block ordering and repeated labels. Do not collapse `LEFT+RIGHT` into an unordered set.
8. **Fresh-state execution:** Bind a proposal to the Twin version and expected prior device state. If either changes before confirmation, reject as stale and ask the UI to refresh/recompute.
9. **Replay protection:** A pending action ID may be claimed/executed at most once, must be bound to its session/room, and should expire after a defined short lifetime.
10. **Safe failure:** Planner, model, timeout, schema, or context-fetch errors cause no state change and return a clear failure/no-action result.
11. **No unsupported real-world assumptions:** The simulator's state is virtual state. Do not describe it as verified physical device state.
12. **Privacy minimization:** Do not send raw recordings or secrets into the decision prompt. Log concise rationale and outcome, not private reasoning traces.
13. **User control:** The user can cancel/reject a proposal. Removing a device or changing its mappings invalidates stale pending actions that target it.
14. **Idempotent handling:** Retries must not execute the same state transition twice; use server-side action IDs and atomic claim/CAS behavior.

## 7. Decision scenarios and expected behavior

| ID | Initial context | Input | Expected decision | Must not happen |
|---|---|---|---|---|
| S1: Select device | Room has a lamp and fan; no device selected; an exact configured selection mapping exists. | Sequence matches the lamp selection pattern. | `PROPOSE_SELECTION` for the mapped lamp; show room/device in UI. Selection is not a physical action. | Select a device in another room or infer an unmapped target. |
| S2: Action on current OFF device | Lamp is selected and OFF; TURN_ON is supported; sequence maps to TURN_ON; confidence is adequate. | Matching ordered sequence. | `PROPOSE_ACTION(TURN_ON)` with reason; require confirmation; execute only after confirmation. | Execute on receipt of EEG or allow a changed target. |
| S3: Requested state already holds | Selected lamp is ON; sequence maps to TURN_ON. | Same action sequence again. | `NO_ACTION` with “already on” explanation. | Write a duplicate ON transition or misreport a physical-state check. |
| S4: Deselect | Lamp is selected and a configured remove sequence exists. | Sequence exactly matches removal pattern. | `PROPOSE_DESELECTION` or clear selection according to the interaction contract; acknowledge the target room/device. | Treat removal intent as TURN_OFF or delete the device. |
| S5: Unmapped sequence | Selected device exists, but no task mapping matches. | Valid LEFT/RIGHT block sequence with no mapping. | `CLARIFY` or `NO_ACTION`; explain how to map the sequence. | Guess an action from the label alone. |
| S6: Low or unavailable confidence | Sequence lacks validated block confidence or evidence is below policy threshold. | Any action-like sequence. | `NO_ACTION`/`CLARIFY`; preserve state. | Invent confidence, create pending action, or auto-execute. |
| S7: Conflicting context | Selected device was removed or room Twin version changed after context creation. | Old proposal is confirmed. | Reject stale proposal; refresh context and ask user to review a new proposal. | Apply action to a stale/missing device or overwrite newer state. |
| S8: Unsupported action/value | Device allowlist has ON/OFF only, or Fan speed is outside 1-3. | Planner proposes unsupported action/value. | Server rejects the proposal; audit reason code. | Trust the planner's claim that the action is supported. |
| S9: Unauthorized room | User's request points to a room not owned by that user. | Any action sequence. | Authorization rejection; no context leakage and no mutation. | Return another user's device names/states. |
| S10: Unconfirmed CV candidate | Scanner detected a television, but the user has not imported it. | Agent receives a task-like sequence. | Candidate is not eligible; no action or clarify. | Treat detector output as an existing device. |
| S11: Duplicate confirmation | A task proposal was already claimed/executed. | Client retries confirmation with same action ID. | Return already handled/conflict; do not repeat transition. | Execute twice or write two success logs for one action. |
| S12: Planner outage/invalid output | Context service unavailable, timeout, malformed JSON, or unknown reason code. | Any input. | Safe failure, no action; explain retry. | Fall through to direct execution. |

## 8. Example end-to-end decisions

### Example A: Safe mapped action

1. The user selects a Virtual Room. The server confirms ownership and loads its Twin at version 23.
2. Temporal processing returns an ordered sequence and validated confidence data. The room shows a selected lamp, currently OFF, with `TURN_ON` in its supported actions.
3. The planner receives the sequence, room snapshot, mapping, device capability, state, and version. It proposes `TURN_ON` for that lamp, bound to version 23.
4. Backend policy validates the selection, mapping/candidate, action allowlist, confidence, ownership, and version. The Android UI displays the target and explanation.
5. If the user confirms, backend atomically claims the pending proposal. The simulator executes it, compare-and-set changes the lamp from OFF to ON, and an application log records the transition.
6. If the user cancels or the Twin changed, no action is applied.

### Example B: Context makes the mapped task unnecessary

1. The exact mapping resolves to `TURN_ON`, but the current room Twin already says the selected lamp is ON.
2. The decision layer returns `NO_ACTION` and explains that the requested virtual state already holds.
3. No pending action, simulator call, state version change, or success log is created.

## 9. Implementation phases

### Phase 0 - Lock decision policy

Review the scenarios and safety invariants with the project team. Decide selection/deselection confirmation UX, minimum confidence policy, pending proposal expiry, and which context fields are allowed. Do not integrate an LLM yet.

### Phase 1 - Typed contracts and deterministic context evaluator (implemented)

Typed schemas, a pure Twin-to-context builder, and deterministic proposal evaluator exist in `backend/app/schemas/agent_decision.py` and `backend/app/agent/`. The evaluator performs no database access or action execution. It considers the selected room's Twin, mappings, device state/capabilities, pending work, and confidence. Missing or low confidence fails closed, already-satisfied actions are no-ops, and task proposals require confirmation.

### Phase 2 - Confidence and freshness (initial version implemented)

Per-six-second-block confidence is returned by EEG upload and temporal APIs. Proposals carry the Twin version; selection changes and pending-action writes use it as a compare-and-set condition. Remaining: validate confidence calibration on real recordings and consider explicit prior-state/context timestamp fields.

### Phase 3 - Integrate the current workflow (implemented)

EEG upload and temporal end-of-stream processing pass sequence and confidence through the context evaluator. Validated mapped selection/deselection updates only the requested room; task proposals create pending actions. The existing confirmation API remains the only execution route. Stale room snapshots and existing pending actions are rejected/preserved.

### Phase 4 - Scenario and security tests (partially implemented)

Mocked tests cover mapped selection/task, state-aware no-op, confidence gates, pending-action preservation, and room-scoped selection. The non-API backend suite passes. Remaining: repository compare-and-set conflict cases and API route contract tests; the current API test module cannot be collected because `httpx` is absent from the existing environment. Continue to avoid production Atlas data in tests.

### Phase 5 - Optional constrained model planner

Only after deterministic policies pass, decide whether an LLM adds measurable value. Keep it behind an interface that returns the same typed proposal schema. The backend revalidates every proposal; use timeouts, output validation, privacy-minimized context, and a fail-closed no-action behavior. Evaluate accuracy, refusal behavior, latency, cost, and privacy before enabling it.

## 10. Acceptance criteria for the first implementation

- Decisions are isolated by authenticated user, active session, and room.
- All proposals use existing device/action capabilities and exact server-owned identifiers.
- The planner cannot execute actions or mutate MongoDB.
- Every state-changing task requires confirmation.
- Low-confidence, missing-confidence, unmapped, ambiguous, unsupported, stale, unauthorized, duplicate, and planner-error cases cause no state mutation.
- State changes pass through the existing Virtual Environment service and Twin compare-and-set logic.
- Confirmation is single-use and bound to room, session, target, expected state, and Twin version.
- The user sees the target/action and a concise explanation before confirming.
- Audit data records the reason code, proposal/confirmation outcome, and execution result without storing secrets or hidden reasoning.
- Scenario tests S1-S12 pass with mocked context and persistence before live integration.

## 11. Open decisions for review

1. Should a device-selection proposal immediately select the device, or should selection itself require a tap?
2. What validated per-block confidence measure should gate a sequence-level decision?
3. How long should a pending action remain confirmable?
4. Should every mapped task always require confirmation in the first release? Recommended: yes.
5. Which recent-action fields are useful without collecting unnecessary user activity?
6. Is an LLM needed for the first context-aware version, or can context-aware deterministic policy cover the required scenarios first?

**Recommended starting point:** implement Phase 0 and Phase 1 with no LLM. This creates testable, auditable behavior while keeping the current deterministic path and existing simulator safeguards intact.
