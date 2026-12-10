# NyayaPath — Android Divorce Legal Information App

This source project adapts the supplied `Agent.py`, `read_mcp.py`, `Vector.py` and the supplied Hindu Marriage Act study-guide PDF into an Android app with a Python API.

## What is included

- Android app (Jetpack Compose): Home, **My Divorce Journey**, legal topic shortcuts and AI chat.
- FastAPI backend using the existing LangChain agent + MCP tool architecture.
- ChromaDB ingestion from the supplied PDF for Sections 13, 13B, 24, 25 and 26.
- Docker / Render deployment files for the private API.
- GitHub Actions workflow to build a debug APK in the cloud (no Android Studio required on the user's laptop).

## Important status and requirements

- This ZIP is the **Android source project**, not a compiled APK.
- The current workspace does not have Android SDK / Gradle installed, so I cannot compile and verify the APK here. The included GitHub Actions workflow performs the Android build in GitHub's cloud runner.
- The Android app needs a reachable backend URL. The default URL (`http://10.0.2.2:8000`) is only for an Android emulator, not a normal phone. For the phone, first deploy the backend and then set the API URL at build time using `-PAPI_BASE_URL=https://YOUR-SERVICE.onrender.com` (see below).
- The backend needs an OpenAI API key. A ChatGPT subscription does not include API usage. Never place the key in the Android app or commit it to GitHub.
- The knowledge base contains only the supplied study guide's selected provisions. It is not a complete legal database or a substitute for current official law or a qualified Indian advocate.

## 1. Upload this project to your GitHub repository

Upload the **contents** of this folder to the root of your repository, preserving the folder structure. Do not upload `.env`, API keys, `.venv`, `divorce_db`, `__pycache__`, or build output. The `.gitignore` excludes these local items.

## 2. Deploy the backend privately

1. Create a Render account and create a new Blueprint from the repository containing this project.
2. Render reads `render.yaml` and builds the backend using `Dockerfile`.
3. In the Render service's Environment settings, add `OPENAI_API_KEY` with your own API key. Keep `OPENAI_MODEL=gpt-4.1-mini` and `CHROMA_DB_DIR=/var/data/divorce_db`.
4. Wait for deployment. Check `https://YOUR-SERVICE.onrender.com/health`; it should return JSON with `status: ok`.
5. Keep the backend URL private if you want the app to remain for personal use. Hosting may incur charges; OpenAI API calls are billed separately.

The Docker startup builds the ChromaDB collection from the supplied PDF before starting FastAPI. The `Vector.py` script extracts the actual section page ranges rather than indexing placeholder strings.

## 3. Build the APK using GitHub Actions from your phone

1. Open your GitHub repository in a browser.
2. Upload the contents of this project to the repository root and commit the files.
3. Open the **Actions** tab. If GitHub asks, enable Actions for the repository.
4. Select **Build NyayaPath Android APK**.
5. Tap **Run workflow** and confirm.
6. When the workflow finishes successfully, open that workflow run and download the `NyayaPath-debug-apk` artifact.
7. Extract the ZIP artifact on your phone and install `app-debug.apk`. Android may ask you to allow installation from that browser/file manager.

### Set the real backend URL in the APK

Before building, edit `android/app/build.gradle.kts` and change the fallback `apiBaseUrl` to your deployed HTTPS backend URL, for example:

```kotlin
val apiBaseUrl = (project.findProperty("API_BASE_URL") as String?) ?: "https://YOUR-SERVICE.onrender.com"
```

Commit that change and run the workflow again. Do not use the emulator-only `10.0.2.2` address on your Motorola phone.

## 4. Local backend test (optional)

From `backend/` on a computer with Python 3.11+:

```bash
python -m venv .venv
# activate the virtual environment
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, add `OPENAI_API_KEY` privately, then run:

```bash
python Vector.py
uvicorn api:app --host 0.0.0.0 --port 8000
```

## Privacy and legal limitations

- Do not enter highly sensitive case details unless you have reviewed the backend host's privacy and data-retention terms.
- The sample API stores recent chat turns in server memory and has no user login or account system. Do not expose it publicly without authentication, rate limiting and a privacy policy.
- The PDF itself says it is a study guide and advises checking the current official Act, amendments, procedural rules and binding judgments. Have the app's legal content reviewed by a qualified Indian advocate before relying on it in a real case.
