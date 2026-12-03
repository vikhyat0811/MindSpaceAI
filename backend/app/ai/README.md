# MindSpaceAI AI Module

Runtime EEG AI code for the MindSpaceAI backend.

## Model contract

- EEGNeX
- Braindecode 1.8.1
- 20 EEG channels
- 1000 samples per window
- 250 Hz
- Input shape: `(20, 1000)`
- Class 0: LEFT
- Class 1: RIGHT

## Required structure

Place this folder at:

`backend/app/ai/`

Keep the trained files at:

`backend/app/models/eegnex_left_right_20ch.pt`
`backend/app/models/normalization.npz`

## Runtime

Raw EEG window
-> train-only channel normalization
-> EEGNeX
-> LEFT/RIGHT probabilities

This module does not implement the sliding-window or temporal-intent
engine. Those are separate modules.

## Recording upload contract

`POST /api/eeg/upload` accepts EDF, BDF, or numeric CSV files up to 64 MiB.
EDF/BDF must provide all 20 expected channel labels at 250 Hz. The backend
selects and orders those channels to match `EXPECTED_CHANNELS`. CSV files must
be a numeric matrix without a header; one axis must contain the 20 channels in
that exact order. CSV samples must use the signal units expected by the saved
normalization artifact. Files with other sampling rates are rejected rather
than silently resampled.

The endpoint predicts the first 1000 samples and feeds the full recording to
the session-scoped Temporal Engine. Stable events are persisted when emitted.

The preprocessing intentionally does not add filtering, ICA,
artifact removal, feature extraction, rereferencing, or other
processing that was not part of the trained model contract.
