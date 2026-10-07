# MindSpaceAI — tests

Supporting verification suite for the MindSpaceAI backend.

## Test files

### `test_eeg.py`
Tests the finalized AI runtime contract:
- 20 × 1000 EEG input
- preprocessing output shape
- invalid shape rejection
- binary LEFT/RIGHT prediction contract
- probability and confidence ranges

### `test_temporal.py`
Tests the implemented Temporal Engine boundaries:
- initial/reset behavior
- partial-window protection
- channel-count validation

The tests intentionally do not replace the Temporal Engine's own
`test_temporal_engine.py` module test file.

### `test_agent.py`
Tests the current Agent-facing Pydantic contracts.

It does not test an Agent implementation because the Agentic AI decision
mechanism is not yet finalized.

### `test_api.py`
Tests the currently implemented FastAPI skeleton:
- `GET /`
- `GET /health`

## Running

From the `backend/` directory with the backend virtual environment active:

```bash
pytest tests -v
```

## Boundary

These tests verify existing contracts and implemented behavior.

They do not invent or freeze:
- Agent technology
- Digital Twin implementation
- MongoDB implementation
- final API surface
- Android behavior

Those will be tested as their corresponding project parts are implemented.
