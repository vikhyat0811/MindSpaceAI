# MindSpaceAI — utils

Supporting utility functions used across the backend.

## Files

### `logging.py`

Provides centralized application logging.

Main functions:

- `setup_logging()` — initializes the common MindSpaceAI logger.
- `get_logger(name)` — returns a component-specific child logger.

Example:

```python
from app.utils.logging import get_logger

logger = get_logger("ai")
logger.info("EEG model inference started")
```

This produces logs using the common application format.

## Boundary

`utils/` contains reusable backend utilities only.

It does not contain:

- EEG model logic
- Temporal Engine logic
- Agent logic
- Digital Twin logic
- MongoDB repositories
- API route handlers
- Android UI

Those responsibilities remain inside their respective project parts.

## Logging principle

Application components should use this centralized logger instead of
creating unrelated logging configurations in individual modules.

The utility does not store logs in MongoDB. Persistence of application
logs belongs to Part 05 — MongoDB Database.
