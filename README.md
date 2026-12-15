# AI Posture Coach
Windows / Python 3.11 (64-bit). Open this folder in VS Code and run in terminal:

    py -3.11 -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe app.py

Open http://127.0.0.1:5000 in Chrome or Edge. Close other camera apps. Place camera at your side, with ear, shoulder and hip visible. Click Start camera, sit comfortably upright and click Calibrate. A sustained deviation for five seconds triggers a sound. Stop & save stores session totals in SQLite. No video is stored. Stop before closing the server (Ctrl+C).

MediaPipe estimates body landmarks; rules compare neck and torso tilt with the calibrated baseline (15 and 12 degrees). These are heuristic thresholds, not clinical measurements. Good time percentage excludes periods without visible landmarks. A side view is required; the app does not automatically verify camera orientation. Single local user only. No authentication or remote deployment. Camera and dependency integration must be tested on the target laptop.
