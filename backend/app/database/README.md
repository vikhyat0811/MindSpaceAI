# MindSpaceAI Python MongoDB Database Layer

This folder is the Python/FastAPI database layer converted from the supplied Node.js + Mongoose `db` folder.

## Collections preserved

- `users`
- `sessions`
- `eeg_records`
- `analysis_results`
- `digital_twin`
- `application_logs`

The actual collection name `digital_twin` is intentionally preserved from the supplied implementation.

## Installation

From the `backend` folder:

```powershell
pip install pymongo python-dotenv bcrypt
```

Then update `requirements.txt`:

```powershell
pip freeze > requirements.txt
```

## Environment

The database layer reads `backend/.env`:

```env
MONGODB_URI=your_mongodb_connection_string
MONGODB_DATABASE=mindspaceai
```

## Important

This folder contains the database connection, collection definitions, and repository operations. FastAPI route files should call these repositories; Android should never connect directly to MongoDB.
