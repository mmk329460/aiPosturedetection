# AI Posture Coach V3.0
Browser-based MediaPipe Pose Landmarker, Flask and JavaScript. No server webcam, no uploaded frames. Front view measures head tilt and shoulder alignment; side view estimates neck and torso inclination. Choose the correct view manually, calibrate upright, and adjust after a sustained five-second deviation. Thresholds are heuristic. Session history is localStorage, per browser, not SQLite. Internet access is required to download the model and JS/WASM from CDNs.

## Windows
In the project folder, use your existing Python environment or create one with `py -3.11 -m venv .venv`. Run `.venv\Scripts\python.exe -m pip install -r requirements.txt` then `.venv\Scripts\python.exe app.py`. Open http://127.0.0.1:5000. Allow camera permission.

## Render
Python 3; build `pip install -r requirements.txt`; start `gunicorn app:app --bind 0.0.0.0:$PORT`. Root directory blank if files are at repository root. HTTPS required for remote camera. No API keys. Use existing service and redeploy latest commit.

## Test
Start camera, allow permission, select front or side view, calibrate, tilt head for five seconds, check warning and timers, stop and save. Test camera permission denial and history. Browser/device/CDN compatibility must be tested on the target device. No clinical diagnosis.
