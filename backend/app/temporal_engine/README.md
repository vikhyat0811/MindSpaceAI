# MindSpaceAI — Temporal Engine

This folder implements Part 02: Sliding Window & Intent Temporal Engine.

## Runtime flow

Continuous EEG `(20, N)`
→ 1000-sample windows
→ Part 01 EEGNeX inference
→ confidence handling
→ majority smoothing
→ stability/confirmation
→ state machine
→ validated `IntentEvent`

## Final runtime configuration

- Sampling rate: 250 Hz
- Window: 1000 samples / 4 seconds
- Step: 500 samples / 2 seconds
- Overlap: 50%
- Confidence threshold: 0.65
- Smoothing history: 3
- Confirmation windows: 3
- Cooldown windows: 2
- Idle windows: 3

## Semantic output

The neural model remains binary:

- LEFT
- RIGHT

The Temporal Engine adds the software-level:

- NO INTENT

Transitions are represented by event metadata, not as a third neural class.

The engine divides signal time into consecutive 6-second blocks. It assigns
each window prediction to the block containing that window's midpoint, then
selects the most frequent LEFT/RIGHT label for that block. Ties are resolved
by summed confidence, then by the latest window label. One output is retained
per block, including repeated labels in adjacent blocks. For example, dominant
block labels `LEFT, LEFT, RIGHT` produce `LEFT → LEFT → RIGHT`. A final partial
block is emitted when `end_of_stream` is true. The sequence describes block
dominance; stable `IntentEvent` records remain separately confidence/stability
gated for action review.

## Boundary

The Temporal Engine stops at validated intent. It does not decide which
real-world action should be executed. That belongs to Part 03 — Agentic AI.

## Integration dependency

This module imports:

```python
from app.ai.inference import predict_eeg
```

Therefore it must be placed inside the existing:

```text
backend/app/temporal_engine/
```

directory of the MindSpaceAI backend.
