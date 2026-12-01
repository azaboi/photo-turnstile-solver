# Photo & Turnstile Solver

FastAPI-based solver service with OCR extraction, admin panel, and batch/tunnel helper scripts.

## Structure

- `app2.py` / `app.py` — Main FastAPI server
- `admin_ui.py` — Admin dashboard UI
- `ocr_extractor.py` — OCR image text extraction
- `test_solve.py` — Test client script
- `bypass.bat` / `test.bat` — Windows launcher scripts

## Setup

1. Create a virtual environment and install dependencies (`fastapi`, `uvicorn`, etc.).
2. Configure environment variables before running:
   - `ADMIN_USERNAME` (default: `admin`)
   - `ADMIN_PASSWORD` (default: `changeme`)
   - `AUTH_TOKEN` (or `tokens.json`)
   - In `bypass.bat`, set your own `BOT_TOKEN` and `CHAT_ID` if using Telegram notifications.
3. Run `py app2.py` or `bypass.bat`.
