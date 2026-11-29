# Mazdoori Saathi
### Your voice. Your earnings. Your records.
A voice-first wage ledger for daily-wage workers in India.

## Features
- Telugu, Hindi and English UI; browser voice recognition uses selected locale.
- Wispr Flow-compatible dictation: focus the text field and dictate into it.
- Local no-key parser for numeric wage/hour phrases, advances and payments.
- Optional OpenAI-compatible LLM endpoint via environment variables; local parser fallback remains available.
- Confirmation/editing before records are saved.
- Earnings, working days, advances, received payments, pending balance and hours.
- Today/week/month/all-time summaries, monthly report and CSV export.
- SQLite persistence through a Docker named volume.

## Run with Docker
Requires Docker Desktop + Compose:
```powershell
docker compose up --build
```
Open http://localhost:3000 and API docs at http://localhost:8000/docs.
Data persists in the `wage_data` volume. `docker compose down -v` deletes it.

## Optional LLM
Copy `.env.example` to `.env`, set `LLM_API_KEY` and optionally `LLM_BASE_URL` / `LLM_MODEL`, then restart. The core app does not need these values. Never commit `.env`.

## Run locally
Backend:
```powershell
cd backend
python -m venv venv
.env\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Frontend in another terminal:
```powershell
cd frontend
npm ci
npm run dev -- --host 0.0.0.0
```

## Voice and language limitations
Speech recognition is provided by the browser Web Speech API and commonly requires Chrome/Edge, microphone permission, HTTPS (except localhost), and often an internet connection. The app selects `te-IN`, `hi-IN`, or `en-IN`; browser transcription quality and code-switching vary by device, accent and noise. The manual text field works with Wispr Flow dictation. The local parser recognizes numeric amounts and common Telugu/Hindi/English wage keywords; it is not a full offline speech/LLM model. If optional LLM is configured, the backend attempts an OpenAI-compatible JSON response and falls back to local parsing on errors.

## Financial calculation
Pending balance = recorded work earnings - recorded advances - received payments. This is a personal ledger, not employer-verified payroll or proof of payment. Work amount is calculated proportionally using an 8-hour standard day unless the user edits it.

## Privacy
Records are stored in the local SQLite database. Optional LLM requests send the spoken/text content to the configured provider. Do not configure an external provider if that is unsuitable for your users.

Built for the Scalar × Wispr Flow Hackathon.
