# MindSpaceAI — core

Supporting backend infrastructure for MindSpaceAI.

## Files

### `config.py`
Centralizes environment-based application configuration.

It currently handles:
- Application name/version
- Environment
- Host/port
- CORS origins
- MongoDB URI/database name
- Secret key value

Secrets and deployment-specific values are read from `backend/.env`.
No credentials are stored in this folder.

### `security.py`
Provides small security utilities:
- `hash_password()`
- `verify_password()`

bcrypt is used for password hashing.

### `auth.py`
Provides signed bearer-token creation and validation. Tokens expire after 24
hours. `SECRET_KEY` must contain at least 32 bytes; the app starts without it,
but registration and login return a configuration error until it is set.

Use `POST /api/auth/register` or `POST /api/auth/login`. Protected routes
accept `Authorization: Bearer <access_token>` and derive user identity from
the verified token.

## Boundary

`core/` is supporting infrastructure.

It does not contain:
- EEG model logic
- Temporal Engine logic
- Agent logic
- Digital Twin logic
- MongoDB repositories
- Android UI
- API route handlers

Those responsibilities remain inside their respective project parts.

## Installation requirement

The backend environment must contain:

```text
python-dotenv
bcrypt
```
