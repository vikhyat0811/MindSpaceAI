# MindSpaceAI — Digital Twin

This module implements the structured Digital Twin layer required by Part 04.

## Responsibilities

- Maintain machine-readable environment/device state.
- Keep explicit device identifiers and supported actions.
- Expose current state to later Agentic AI/API layers.
- Execute only registered software actions.
- Update the Digital Twin only after successful execution.
- Keep Digital Twin state separate from the future visual Virtual Environment.
- Remain independent of MongoDB; persistence can be integrated later.

## Current software-only environment

The prototype contains:
- `lamp_01`
- `fan_01`
- `tv_01`

These are implementation fixtures for the current software-only demonstration, not claims about the user's physical room.

## Architecture

Validated Intent -> Agentic AI -> Action Proposal -> Confirmation -> Action Executor
-> Virtual/Simulated Result -> Digital Twin Update

## Not implemented here

- Camera/VLM perception
- Physical device control
- Virtual rendering engine
- MongoDB persistence
- Agentic reasoning
- HTTP API routes

Those remain separate layers/modules.

## Tests

Run from `backend/`:

`pytest app/digital_twin/test_digital_twin.py -v`
