# MindSpaceAI: Setup and Run Guide

This guide is for teammates setting up the current Android app and FastAPI
backend on their own computer. It covers the prototype as it exists today.

## What you need

- Git
- Python 3.11 (64-bit recommended)
- Android Studio with Android SDK Platform 37 and a JDK supported by the
  included Gradle wrapper (JDK 17 or newer recommended)
- A physical Android phone running Android 13 (API 33) or newer; the project
  sets `minSdk` to 33
- A MongoDB database: either a local MongoDB server or a dedicated Atlas test
  database
- For phone testing, an Android phone and computer connected to the same
  reachable Wi-Fi network

The repository includes the EEGNeX model checkpoint and its normalization
artifact. No EEG recording is included; use only recordings you are allowed to
process and that meet the input contract below.

## 1. Get the code

```powershell
git clone https://github.com/vikhyat0811/MindSpaceAI.git
cd MindSpaceAI
```

Do not commit local configuration, credentials, EEG recordings, model
downloads, or APK files. The root `.gitignore` excludes these local artifacts.

## 2. Configure MongoDB for development

Use a **separate development/test database**, never the project owner's
production cluster. Each teammate should use their own database credentials.

For Atlas:

1. In Atlas, create or select a development project and cluster.
2. Create a database user with a strong password.
3. Add the teammate computer's current **public** IP address to that project's
   Network Access list. The phone and computer still need to share reachable
   Wi-Fi for phone-to-backend traffic; Atlas access uses the computer's public
   egress IP.
4. Copy the cluster's Python connection string. Replace its username/password
   placeholders and URL-encode special characters in the password.
5. Use a database name such as `mindspaceai_dev`; do not use production data.

For local MongoDB, start the local server and use
`mongodb://localhost:27017` instead.

Create a local environment file:

```powershell
Copy-Item backend/.env.example backend/.env
```

Edit `backend/.env` and set:

```dotenv
MONGODB_URI=<your local or development Atlas connection string>
MONGODB_DATABASE=mindspaceai_dev
SECRET_KEY=<a unique random secret of at least 32 bytes>
ROOM_CV_MODEL_NAME=yoloe-26n-seg.pt
```

Generate a suitable signing secret locally with:

```powershell
py -c "import secrets; print(secrets.token_urlsafe(48))"
```

Paste the result into `.env`; do not paste it into chat, source files, or Git.
The backend loads `backend/.env` automatically. The file is ignored by Git.

## 3. Install and start the backend

From the repository root in PowerShell:

```powershell
py -3.11 -m venv backend/venv
backend/venv/Scripts/python.exe -m pip install --upgrade pip
backend/venv/Scripts/python.exe -m pip install -r backend/requirements.txt
```

Start the API:

```powershell
cd backend
.\venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Keep this terminal open while using the Android app. Check backend and MongoDB
connectivity at:

- Health: `http://127.0.0.1:8000/health`
- Interactive API docs: `http://127.0.0.1:8000/docs`

The health response should report `healthy` and `connected`. On first room scan,
YOLOE may need to download its checkpoint and text encoder; allow outbound
network access and enough disk space. The model is a prototype detector, so
review its suggestions. Check the model and package licensing before using it
in a distributed or commercial product.

## 4. Point Android at the backend

Open the `frontend/` folder in Android Studio and let Gradle sync. The project
uses Android SDK 37 and the provided Gradle wrapper.

### Android emulator

With no custom URL configured, the app uses
`http://10.0.2.2:8000/`, which reaches the host computer from the standard
Android emulator. Keep the backend running on port 8000.

### Physical Android phone

1. Connect the phone and computer to the same Wi-Fi network. Guest Wi-Fi or
   client isolation can prevent them from reaching each other.
2. Find the computer's current private IPv4 address (on Windows, run
   `ipconfig` and look under the connected Wi-Fi adapter; it often resembles
   `192.168.0.5`).
3. In `frontend/local.properties`, preserve any existing `sdk.dir` entry and
   add or update:

   ```properties
   mindspace.backend.url=http://<COMPUTER-LAN-IP>:8000/
   ```

   `local.properties` is machine-specific and ignored by Git. Do not use
   `127.0.0.1` or `localhost` here; those addresses point to the phone itself.
4. Allow Python/port 8000 through Windows Firewall on the **Private** network
   profile if prompted. Do not expose this development server to public
   networks.
5. On the phone, open `http://<COMPUTER-LAN-IP>:8000/health` in a browser. Fix
   this connection before debugging app login or API calls.

The computer's LAN address can change when it reconnects to Wi-Fi. Update
`frontend/local.properties` and rebuild the app if it changes.
This HTTP setup is for isolated development networks only. Use HTTPS and a
properly deployed backend before distributing the app beyond development.

## 5. Build and install Android

From PowerShell:

```powershell
cd frontend
.\gradlew.bat :app:assembleDebug
```

The debug APK is generated at:

```text
frontend/app/build/outputs/apk/debug/app-debug.apk
```

Install it from Android Studio or copy it to the phone. Android may ask you to
allow installation from that file source. A debug APK is for development and
testing, not a signed production release.

## 6. First-use workflow

1. Start MongoDB access and the backend, then verify `/health`.
2. Launch the app and register a test account or log in.
3. Open **Virtual Rooms** to create a named room and add devices/mappings, or
   open **Digital Twins** to inspect each room's saved device state.
4. On the Digital Twins page, **Analyze a new room** creates a new
   `Scanned Room N` before opening video scan. It does not target a previously
   active room. Review/edit suggestions and explicitly add selected devices.
5. Review intent mappings for those devices before trying to control them.
6. EEG upload is available inside a Virtual Room. A mapped task requires user
   confirmation before the simulated action updates that room's Digital Twin.

## EEG upload input requirements

- EDF/BDF: 250 Hz and all 20 expected channels, with labels the backend can
  identify. The backend orders recognized channels for the model.
- CSV: numeric data with no header, exactly the model's 20 channel rows or
  columns (the loader detects orientation), in training channel order, with the
  physical units expected by the saved normalization artifact.
- The classifier consumes 20 channels by 1,000 samples per window. Inference
  uses overlapping windows; outputs are grouped into six-second intent blocks.
- Non-250 Hz files are rejected. Do not assume arbitrary EEG recordings are
  compatible just because they can be selected in the app.

Real EEG-to-action behavior has not yet been verified with representative
recordings. The app currently supports uploaded recordings, not a live EEG
device.

## Run backend tests

From the repository root:

```powershell
backend/venv/Scripts/python.exe -m pytest backend/tests -v
```

Some tests use mocks and synthetic data; a passing test suite does not replace
real EEG, video, Atlas, or on-device integration checks.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `/health` reports database disconnected | Verify `backend/.env`, Atlas username/password, database name, IP Access List, and that the selected cluster is running. Restart the backend after changing `.env`. |
| Phone cannot reach port 8000 | Confirm the backend uses `--host 0.0.0.0`, both devices share reachable Wi-Fi, the URL uses the computer's current LAN IPv4 address, and Windows Firewall permits port 8000 on Private networks. |
| App login says failed to connect | Open the phone's `/health` URL first. Check `frontend/local.properties` and rebuild after changing the backend URL. |
| Login/register returns 4xx | Check the response body and field validation. A 401 indicates authentication failed; a 422 indicates invalid/missing request fields. |
| Room scan reports model unavailable | Install backend requirements, ensure outbound network is available for the first model/text-encoder load, then review backend terminal errors. |
| Gradle cannot build | Open `frontend/` in Android Studio, install SDK 37, sync dependencies, and ensure the configured JDK is supported by the included Gradle wrapper. |

## Current prototype boundaries

- Agentic actions use configured intent sequences and deterministic rules;
  broader context-aware decision-making is still planned.
- The Virtual Environment is a simulator. Physical smart-home device
  integrations are not included.
- The room scanner produces suggestions that users must review. Its accuracy
  has not been validated on real walkthrough videos.
- History/backend integration, real EEG validation, and some Android/on-device
  workflow checks remain on the project backlog. See internal development
  notes in the maintainers' local copy; those notes are intentionally not
  tracked in this public repository.
