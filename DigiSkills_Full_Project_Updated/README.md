# DigiSkills – Digital Literacy Training Application

Updated full-stack project based on the supplied DigiSkills HTML frontend.

## Features
- Welcome page with learner Sign up and Login.
- Personal dashboard with the signed-in learner's name and module progress.
- Six separate learning modules. Each module shows its related YouTube lesson at the top when the learner clicks **Start**.
- Each module has an estimated duration of 10 minutes.
- Practice Lab: password strength checker, phishing awareness exercise and keyboard shortcuts.
- Flask backend with SQLite learner accounts and per-user progress.
- Passwords are stored as secure hashes (not plain text).
- Completing all six modules automatically unlocks the personalised certificate.
- Certificate shows the registered learner's name, issue date and total estimated learning duration (60 minutes / 1 hour).
- Browser print dialog can save the certificate as PDF.

## Run in VS Code on Windows
1. Extract `DigiSkills_Full_Project.zip`.
2. Open VS Code → **File → Open Folder** → select `DigiSkills_Full_Project`.
3. Open **Terminal → New Terminal**.
4. Create a virtual environment:
   ```powershell
   py -m venv .venv
   ```
5. Activate it:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   If activation is blocked, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.
6. Install packages:
   ```powershell
   pip install -r requirements.txt
   ```
7. Start the website:
   ```powershell
   python app.py
   ```
8. Open `http://127.0.0.1:5000` in Chrome or Edge. Keep the terminal running.

## Learner steps
1. Create an account using your full name, email and password.
2. Login to open your personal dashboard.
3. Open **Modules** and click **Start** on a module.
4. Watch the related video shown above the lesson, read the lesson, then click **Mark as complete**.
5. Repeat for all six modules. The certificate unlocks automatically after the sixth module is completed.
6. Open **Certificate**. Your registered name is prefilled; edit it if needed and select **Print / Save as PDF**.

## Database and API
The database is created automatically at `instance/digiskills.db` when the application starts.
- `POST /api/signup` – create a learner account.
- `POST /api/login` – login.
- `GET /api/me` – current login and progress.
- `POST /api/logout` – logout.
- `POST /api/progress` – save current learner progress.
- `GET /api/health` – server health check.

## Important notes
- YouTube playback requires an internet connection. If a video cannot be embedded, use the **open the video on YouTube** link below its player.
- Module durations are estimated learning durations, not a stopwatch or verified attendance record.
- This is a local educational project. Before public deployment, set a strong random Flask `SECRET_KEY`, enable HTTPS, configure secure cookies, and use a production WSGI server instead of Flask's development server.
