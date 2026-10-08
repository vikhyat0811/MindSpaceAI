# MindSpaceAI — Virtual Environment

## Part 04 role

The Virtual Environment is the simulated/visual execution space described in
the Part 04 architecture. The Digital Twin is the structured world-state
representation; this module provides the software-side simulated environment
that can execute an approved action and return an observed result.

The Android UI will later provide the visual presentation. This Python module
does not render UI.

## Current architecture

Agentic AI
    ↓
Action Proposal
    ↓
User Confirmation / Backend Policy
    ↓
Virtual Environment Executor
    ↓
Simulated Result
    ↓
Digital Twin Update
    ↓
Android Refresh

## State representation

The environment contains:

- environment identity and name
- user position/orientation fields
- stable object identifiers
- object type/name
- optional position
- state
- additional properties
- explicitly allowed actions

Current software-only demonstration objects:

- `lamp_01`
- `fan_01`
- `tv_01`

These are implementation fixtures for the prototype, not claims about the
user's real room.

## What this module deliberately does NOT implement

- Agentic AI reasoning
- raw EEG processing
- Digital Twin persistence
- MongoDB
- HTTP API routes
- camera/VLM perception
- physical-device control
- Android UI rendering
- Unity/Three.js or another final visual renderer

The Part 04 document leaves room-capture method, VLM, exact rendering
technology, physical-device integration and synchronization details open.
This module therefore establishes the execution contract without pretending
those decisions are finalized.

## Test location

Move `test_virtual_environment.py` into the project's central:

`backend/tests/`

folder.
