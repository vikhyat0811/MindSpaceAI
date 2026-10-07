# MindSpaceAI Schemas

This folder contains the Pydantic contracts shared by the MindSpaceAI
backend modules and API layer.

## Purpose

Schemas define how data moves between modules.

They are NOT MongoDB models.

Database models/repositories are responsible for persistence.
Schemas are responsible for validated runtime/API data contracts.

## Architecture

Android
    ↓
API
    ↓
schemas
    ↓
AI / Temporal Engine / Agent / Digital Twin / Actions
    ↓
Database

## Current contracts

### EEG

`EEGWindowRequest`

One EEGNeX-sized input:

- 20 channels
- 1000 samples/channel
- 250 Hz
- channel-first `[20][1000]`

`EEGPredictionResponse`

Contains:

- prediction
- class_id
- left_probability
- right_probability
- confidence

### Intent

`IntentEventSchema`

Canonical temporal semantic values:

- NO INTENT
- LEFT
- RIGHT

Transitions are metadata, not a new EEG class.

### Agent

`AgentDecisionRequest`

Contains a validated `IntentEventSchema` plus optional user/twin
references.

`AgentDecisionResponse`

Contains the proposed action and whether confirmation is required.

### Digital Twin

`DeviceState`
`EnvironmentState`
`DigitalTwinState`

These describe the current environment and devices available to the
agent.

### Actions

`ActionRequest`
`ActionResponse`

These define the boundary between an approved decision and action
execution.

## Important design boundary

The data flow is:

EEG
  ↓
AI
  ↓
Temporal Engine
  ↓
IntentEvent
  ↓
Agent
  ↓
AgentDecision
  ↓
User Confirmation
  ↓
ActionRequest
  ↓
Action Execution
  ↓
ActionResponse
  ↓
Digital Twin update

The Agent does not use raw EEG to determine temporal stability.
The Temporal Engine owns that responsibility.

## Validation

All schemas reject unexpected fields where strict API contracts are
appropriate. This helps prevent accidental mismatches between Android,
FastAPI and internal modules.
