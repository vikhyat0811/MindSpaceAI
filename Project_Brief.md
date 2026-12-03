# NEUROVISION AGENT

## Comprehensive Project Brief for AI Coding Agents

---

## 1. Project Overview

**Project Name:** NeuroVision Agent/MindSpaceAI
**Project Category:** EEG-Based Brain-Computer Interface (BCI), Artificial Intelligence, Agentic AI, Digital Twin, and Android Application.

NeuroVision Agent is a software-based Brain-Computer Interface system designed to interpret human Motor Imagery (MI) signals from EEG data, translate them into meaningful intentions, and use an intelligent AI agent to interact with a software-based Digital Twin and virtual environment.

The system aims to create an intelligent, modular, closed-loop architecture in which brain activity is processed, interpreted, temporally validated, converted into an action decision, and executed in a virtual environment.

The project combines:

- EEG Signal Processing
- Motor Imagery Classification
- Deep Learning
- Temporal Intent Recognition
- Agentic AI
- AI-Based Action Decision-Making
- Digital Twin
- Virtual Environment and Virtual Devices
- Backend Services and APIs
- Database Persistence
- Android Application

The current development phase focuses exclusively on a software-based implementation. Physical IoT devices and hardware integrations are not currently part of the implementation scope.

---

## 2. Core Objective

The primary objective is to develop an intelligent BCI system that can:

1. Process EEG signals.
2. Recognize Motor Imagery intentions.
3. Predict intended actions from EEG signals.
4. Validate predictions through a temporal processing system.
5. Convert stable intentions into actionable commands.
6. Pass validated intentions to an Agentic AI layer.
7. Allow the AI agent to evaluate the intention and context.
8. Execute permitted actions in a virtual environment.
9. Update the Digital Twin state.
10. Record predictions, actions, and execution results.
11. Provide users with an Android application to interact with and monitor the system.

The system must be modular, scalable, maintainable, and designed for future extensions.

---

## 3. System Workflow

The intended architecture follows this workflow:

EEG SIGNAL
↓
EEG PREPROCESSING
↓
EEG DEEP LEARNING MODEL
↓
MOTOR IMAGERY CLASSIFICATION
↓
TEMPORAL INTENT ENGINE
↓
STABLE INTENT
↓
AGENTIC AI DECISION LAYER
↓
ACTION VALIDATION / SAFETY
↓
DIGITAL TWIN / VIRTUAL ENVIRONMENT
↓
STATE UPDATE
↓
DATABASE PERSISTENCE
↓
ANDROID APPLICATION / USER FEEDBACK

### Workflow Explanation

### Stage 1: EEG Input

The system receives EEG data from a recording, dataset, or supported input pipeline.

The EEG data must follow the expected model input contract.

### Stage 2: Preprocessing

EEG data undergoes preprocessing and formatting before inference.

Preprocessing must remain consistent with the preprocessing pipeline used during model training.

### Stage 3: EEG Classification

The trained deep learning model classifies the EEG input into a Motor Imagery category.

The current classification scope is:

- LEFT
- RIGHT

The model must provide an output that can be interpreted by the subsequent temporal processing system.

### Stage 4: Temporal Intent Engine

Individual model predictions should not automatically trigger actions.

The Temporal Intent Engine evaluates consecutive predictions to determine whether an intention is sufficiently stable.

The engine may consider:

- Prediction confidence
- Prediction consistency
- Temporal windows
- Stability
- Thresholds
- Smoothing
- Intent persistence
- State transitions

Its output should represent a stable intention rather than a single noisy prediction.

Possible outputs include:

- NO INTENT
- LEFT
- RIGHT

### Stage 5: Agentic AI

The Agentic AI system receives validated intentions.

The agent is responsible for interpreting the intent, considering available context, selecting a suitable action, and ensuring that the action follows the system's rules.

The agent should not blindly execute every EEG classification.

The Agentic AI layer is intended to support:

- Context-aware decision-making
- Action selection
- Rule-based safety
- Action validation
- Confirmation mechanisms when necessary
- Interaction with the Digital Twin
- Execution-result awareness

This layer is an important component of the project's future development.

### Stage 6: Digital Twin

The Digital Twin represents the system's virtual environment and virtual entities.

The Digital Twin should maintain a consistent state representing virtual objects, devices, and actions.

The system should be able to execute permitted actions in the virtual environment and update the corresponding state.

### Stage 7: Persistence

The system should persist relevant information, including:

- EEG predictions
- Intent processing results
- Agent decisions
- Action execution results
- Digital Twin state changes
- Sessions
- History

MongoDB is intended to support persistence.

### Stage 8: Android Application

The Android application serves as the user-facing interface.

It should communicate with the backend through APIs and display relevant information such as:

- EEG predictions
- Intent status
- Agent decisions
- Digital Twin state
- Virtual environment state
- History
- Session information
- System status

The Android application is not intended to independently duplicate the backend decision-making logic.

The backend remains the central authority for model inference, temporal processing, decision logic, and execution.

---

## 4. Current Technology Stack

### Backend

- Python
- FastAPI
- REST API
- MongoDB
- PyTorch

### EEG Model

- EEGNeX-based deep learning architecture
- Binary Motor Imagery classification
- LEFT / RIGHT classification

### Temporal Processing

- Temporal Intent Engine
- Prediction smoothing
- Confidence thresholding
- Intent stability evaluation
- Temporal state management

### Agentic AI

- Agent-based decision-making architecture
- Context-aware actions
- Rule-based action validation
- Safety and confirmation mechanisms

### Digital Twin

- Software-based Digital Twin
- Virtual environment
- Virtual devices
- Virtual state management
- Action execution

### Android Application

- Android
- Kotlin
- Jetpack Compose
- Retrofit-based backend communication

### Database

- MongoDB

---

## 5. Current EEG Model Implementation

The current project uses an EEGNeX-based model for Motor Imagery classification.

### Classification Scope

Binary Motor Imagery classification:

- LEFT
- RIGHT

### Current Model Input

The current inference implementation is expected to use:

- 20 EEG channels
- 1,000 samples per input window
- 250 Hz sampling rate

The model input contract must be verified directly against the actual model implementation and training pipeline before modifying any inference code.

### Model Files

The current model artifact is expected to be located at:

`backend/app/models/eegnex_left_right_20ch.pt`

The normalization artifact is expected to be located at:

`backend/app/models/normalization.npz`

These paths must be verified against the actual repository structure.

### Important Model Requirements

Codex must not independently change:

- EEG channel ordering
- Number of channels
- Sampling frequency
- Window length
- Model architecture
- Normalization parameters
- Input tensor dimensions
- Prediction mapping

without first inspecting the actual implementation and determining whether the proposed change is compatible with the trained model.

Model preprocessing and inference must remain consistent.

---

## 6. Temporal Intent Engine

The Temporal Intent Engine is responsible for filtering unstable EEG classification outputs and determining whether the user has expressed a consistent intention.

The engine must avoid triggering actions based on isolated or unstable predictions.

It should evaluate model outputs across time.

The engine should support:

- Temporal prediction aggregation
- Confidence evaluation
- Intent stability
- Threshold-based validation
- Prediction smoothing
- Intent state transitions
- NO INTENT handling

The system should distinguish between:

- Raw EEG classification
- Temporally validated intent
- Agent-approved action

These are three different stages and must not be conflated.

### Important Architectural Requirement

Temporal processing must be designed to avoid accidental cross-user, cross-session, or cross-request state contamination.

Codex must inspect the current implementation to determine whether temporal state is correctly isolated.

---

## 7. Agentic AI Layer

The Agentic AI layer is responsible for converting validated intentions into contextually appropriate actions.

The intended architecture includes:

EEG INTENT
↓
AGENT CONTEXT
↓
ACTION EVALUATION
↓
RULES / SAFETY VALIDATION
↓
ACTION DECISION
↓
DIGITAL TWIN EXECUTION

The agent must not treat every classification as an automatically executable command.

The agent should support:

- Context evaluation
- Action mapping
- Action validation
- Safety rules
- Confirmation mechanisms
- Execution result handling
- State awareness

The Agentic AI module should remain independent of the EEG model implementation.

The EEG model should classify intentions. The Agentic AI system should interpret validated intentions and decide how the virtual environment should respond.

---

## 8. Digital Twin and Virtual Environment

The Digital Twin is a software-based virtual representation of an environment.

It should contain virtual objects, entities, and devices whose states can change through validated actions.

The system should support:

- Virtual entity management
- Virtual device state management
- Action execution
- State updates
- Action validation
- Execution results
- State persistence where applicable

The virtual environment must be modular.

The Digital Twin should not directly depend on the EEG model.

It should receive commands through the appropriate higher-level system components.

---

## 9. Backend Architecture

The backend is the central integration layer.

It should coordinate:

- EEG model inference
- Temporal intent processing
- Agentic AI
- Digital Twin
- Virtual environment
- Database
- Android API communication

The backend is expected to use FastAPI.

The backend should maintain clean modular separation.

The current architecture is expected to contain modules similar to:

- `api`
- `core`
- `database`
- `digital_twin`
- `models`
- `temporal_engine`
- `utils`
- `virtual_environment`

Codex must inspect the actual repository before assuming these directories or their contents exist.

The backend should avoid tightly coupling unrelated components.

Each module should have a clear responsibility.

---

## 10. API Architecture

The system is expected to expose APIs for EEG inference, temporal processing, Digital Twin interaction, virtual environment interaction, and system management.

Known or expected endpoint areas include:

### EEG

`/api/eeg/predict`

Responsible for EEG inference.

### Temporal Processing

`/api/temporal/process`

Responsible for temporal validation and intent processing.

### System Reset

The system may expose reset functionality for temporal states, sessions, or the virtual environment.

### Digital Twin

Digital Twin APIs should allow supported state queries and validated state updates.

### Virtual Environment

Virtual environment APIs should allow interaction with supported virtual entities and actions.

These are architectural expectations, not guaranteed current implementations.

Codex must inspect the actual API routes, request schemas, response schemas, and implementations.

Codex must never assume an endpoint exists merely because it is listed in this document.

---

## 11. MongoDB Integration

MongoDB is intended to support persistence across relevant system components.

The backend should maintain a consistent database architecture.

Potentially persisted data includes:

- Prediction records
- Sessions
- Intent events
- Agent decisions
- Virtual action execution records
- Digital Twin state
- History

Codex must inspect:

- MongoDB configuration
- Connection lifecycle
- Database naming
- Collection naming
- Data models
- ObjectId handling
- Serialization
- Error handling
- Session associations
- API integration

Database operations should be appropriately separated from API routes.

---

## 12. Android Application

The Android application is intended to interact with the backend.

The Android application should not independently implement the core EEG model inference, temporal engine, or Agentic AI logic unless a specific requirement calls for it.

Its responsibility is to communicate with backend services and present system information.

The application is expected to use:

- Kotlin
- Jetpack Compose
- Retrofit

Codex must inspect the existing Android project and determine:

- API base URL configuration
- Retrofit setup
- API interfaces
- Request models
- Response models
- ViewModels
- UI state
- Error handling
- Backend connectivity
- History integration
- Session integration
- Digital Twin integration

Android and backend API contracts must match.

---

## 13. Current Development Priority

The immediate development priority is NOT to redesign the entire project.

The priority is to verify the correctness and integrity of the existing codebase.

The project should be reviewed systematically before substantial new features are implemented.

### Priority 1: Codebase Audit

Inspect the complete project.

Determine:

- Whether the architecture is correct
- Whether modules are properly separated
- Whether files are in appropriate locations
- Whether imports are valid
- Whether code is duplicated
- Whether modules have circular dependencies
- Whether error handling is appropriate
- Whether configuration is properly managed
- Whether there are incomplete implementations
- Whether there are unused components

### Priority 2: EEG Model and Inference

Verify:

- Model loading
- Checkpoint compatibility
- Input tensor shape
- EEG channel ordering
- Sampling rate
- Input window size
- Normalization
- Preprocessing
- Prediction mapping
- Probability or confidence interpretation
- Error handling

### Priority 3: API Integrity

Verify:

- Endpoint definitions
- HTTP methods
- Request schemas
- Response schemas
- Route registration
- Internal module connections
- Error responses
- API dependencies

### Priority 4: Temporal Engine

Verify:

- Temporal logic
- Confidence thresholds
- State transitions
- Prediction aggregation
- Stability
- Reset behavior
- Session isolation
- Thread safety where applicable

### Priority 5: Database

Verify:

- MongoDB connectivity
- Database initialization
- CRUD operations
- Collections
- Serialization
- Persistence
- Error handling

### Priority 6: Digital Twin

Verify:

- Digital Twin state
- Virtual entity representation
- Action execution
- State transitions
- Validation
- API integration

### Priority 7: Agentic AI

Determine the current implementation status.

Identify:

- Existing components
- Missing components
- Integration requirements
- Safety mechanisms
- Decision logic

Do not replace existing components before understanding their purpose.

### Priority 8: Android Integration

Verify:

- Backend connectivity
- API contracts
- Retrofit
- Request/response mapping
- UI state
- Error handling

### Priority 9: End-to-End Integration

Eventually verify the complete flow:

EEG Input
→ Model Prediction
→ Temporal Intent
→ Agent Decision
→ Virtual Action
→ Digital Twin Update
→ Database
→ Android UI

---

## 14. Development Rules for Codex

Codex must follow these rules throughout development.

### Rule 1: Inspect Before Editing

Before modifying any file, inspect the relevant files and their dependencies.

Never blindly replace code.

### Rule 2: Understand Existing Architecture

Do not redesign the architecture without first understanding the current implementation.

### Rule 3: Preserve Existing Working Components

Do not remove functioning features unnecessarily.

### Rule 4: Avoid Unnecessary Rewrites

Prefer targeted changes over rewriting entire modules.

### Rule 5: Maintain Modularity

Keep EEG inference, temporal processing, Agentic AI, Digital Twin, database, API, and Android concerns separated.

### Rule 6: Verify API Contracts

When modifying backend APIs, check their consumers, including the Android application.

### Rule 7: Protect Model Compatibility

Never modify the trained model's input contract without understanding the consequences.

### Rule 8: Do Not Hardcode Secrets

Do not expose:

- Database credentials
- API keys
- Tokens
- Secrets

Use configuration and environment variables.

### Rule 9: Test Changes

Every meaningful change must be validated.

Use existing tests when available.

Add tests when appropriate.

### Rule 10: Explain Changes

After modifying code, provide:

- Files modified
- What changed
- Why it changed
- Tests performed
- Test results
- Remaining issues

### Rule 11: Do Not Claim Untested Functionality Works

Clearly distinguish:

- Implemented
- Tested
- Partially tested
- Not tested

### Rule 12: Avoid Destructive Operations

Do not delete major modules, model files, databases, configurations, or project structure without explicit justification and approval.

### Rule 13: Work Incrementally

Implement and validate changes in small steps.

Do not make large unrelated modifications simultaneously.

### Rule 14: Maintain Documentation

Update relevant documentation when architectural or implementation changes are made.

---

## 15. Initial Task for Codex

Upon reading this document, Codex should NOT immediately modify the project.

Its first task is to perform a comprehensive READ-ONLY CODEBASE AUDIT.

### Phase 1: Repository Inspection

Inspect the complete repository and identify:

- Project structure
- Backend structure
- Android structure
- EEG model files
- Database implementation
- API routes
- Temporal engine
- Digital Twin
- Virtual environment
- Agentic AI implementation
- Configuration
- Tests
- Documentation

### Phase 2: Architecture Mapping

Create a detailed representation of the actual architecture.

Identify how each module communicates with other modules.

Document the actual workflow from EEG inference to virtual action.

### Phase 3: Integrity Audit

Identify:

- Broken imports
- Missing files
- Incorrect API contracts
- Unused APIs
- Incorrect model input assumptions
- Preprocessing mismatches
- Database issues
- State-management issues
- Incomplete implementations
- Potential bugs
- Integration problems
- Security issues
- Testing gaps

### Phase 4: Android and Backend Connectivity

Inspect the Android application and backend communication.

Verify whether the APIs consumed by Android actually exist and whether their request and response structures match.

### Phase 5: Audit Report

Produce a comprehensive report containing:

1. Executive Summary
2. Actual Project Architecture
3. Repository Structure
4. EEG Model Audit
5. Preprocessing Audit
6. API Audit
7. Temporal Engine Audit
8. Database Audit
9. Digital Twin Audit
10. Agentic AI Audit
11. Android Audit
12. Integration Audit
13. Security Audit
14. Testing Audit
15. Critical Bugs
16. Major Issues
17. Minor Issues
18. Missing Components
19. Recommended Fixes
20. Prioritized Development Roadmap

### Phase 6: STOP

After producing the audit report, stop.

Do not automatically modify files.

Do not implement the recommended fixes until the project owner reviews the report and explicitly approves the next development phase.

---

## 16. Long-Term Vision

The long-term goal is to create a robust, intelligent, modular, software-based EEG Brain-Computer Interface that integrates EEG-based intention recognition with contextual AI decision-making and a stateful Digital Twin.

The system should progressively evolve toward a complete closed-loop intelligent environment:

EEG
→ AI INTENT RECOGNITION
→ TEMPORAL VALIDATION
→ AGENTIC DECISION-MAKING
→ SAFETY VALIDATION
→ DIGITAL TWIN EXECUTION
→ ENVIRONMENT STATE UPDATE
→ FEEDBACK
→ CONTINUOUS INTERACTION

The architecture should be designed with extensibility in mind, allowing future integration of:

- Additional Motor Imagery classes
- More advanced EEG models
- Improved temporal processing
- Context-aware Agentic AI
- Multimodal inputs
- More complex Digital Twins
- Advanced virtual environments
- Future hardware integrations

However, these extensions must not compromise the stability and correctness of the current implementation.

---

## FINAL INSTRUCTION

Your first responsibility is to understand the project as it currently exists.

Treat this document as the project's intended direction and architectural context, not as proof that every component has already been implemented.

Inspect the actual codebase.

Verify all assumptions.

Report findings objectively.

Do not modify code during the initial audit.

Wait for explicit approval before beginning implementation.

The goal is to improve the existing NeuroVision Agent systematically, not to blindly rewrite it.
