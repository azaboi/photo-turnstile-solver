# Photo & Turnstile Solver

FastAPI-based Turnstile & OCR captcha solver service with admin dashboard, standalone OCR API, and Telegram automation scripts.

## Structure

- `bypass.bat` — Starts `core/app2.py` with Cloudflare Tunnel & optional Telegram notification
- `start_ocr.bat` — Starts `core/ocr_api.py` (XEvil-compatible local OCR API)
- `test.bat` — Runs `core/test_solve.py`
- `core/`
  - `app2.py` — Main FastAPI Turnstile & solver server
  - `ocr_api.py` — Local OCR HTTP API
  - `ocr_extractor.py` — OCR image text extraction logic
  - `admin_ui.py` — Admin dashboard UI
  - `startrasm2.py` — Telethon client using the local OCR API
  - `test_solve.py` — Test client script

## Setup

1. Create a virtual environment inside `core/captcha_env` and install dependencies (`fastapi`, `uvicorn`, `telethon`, `aiohttp`, `opencv-python`, etc.).
2. Configure environment variables before running:
   - `ADMIN_USERNAME` (default: `admin`)
   - `ADMIN_PASSWORD` (default: `changeme`)
   - `AUTH_TOKEN` (or `core/tokens.json`)
   - `API_ID` & `API_HASH` (for `core/startrasm2.py`)
   - In `bypass.bat`, set your own `BOT_TOKEN` and `CHAT_ID` if using Telegram notifications.
3. Run `bypass.bat` or `start_ocr.bat`.
