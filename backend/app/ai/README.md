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

The preprocessing intentionally does not add filtering, ICA,
artifact removal, feature extraction, rereferencing, or other
processing that was not part of the trained model contract.
