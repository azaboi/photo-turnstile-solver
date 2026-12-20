import asyncio
import json
import logging
import os
import time
import uuid
from contextlib import asynccontextmanager
from typing import Dict, Optional
from urllib.parse import parse_qs

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from ocr_extractor import extract_text_from_base64, get_reader

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [OCR-API] %(levelname)s: %(message)s",
)
logger = logging.getLogger("ocr_api")

TOKENS_FILE = "tokens.json"
DEFAULT_TOKENS = [os.environ.get("AUTH_TOKEN", "YOUR_AUTH_TOKEN")]
JOB_TTL_SECONDS = 600

security = HTTPBearer(auto_error=False)
jobs: Dict[str, dict] = {}


def load_tokens() -> set[str]:
    """tokens.json faylidan ruxsat etilgan Bearer tokenlarni yuklaydi."""
    if os.path.exists(TOKENS_FILE):
        try:
            with open(TOKENS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list) and data:
                    return {str(t).strip() for t in data if str(t).strip()}
        except Exception as e:
            logger.error(f"tokens.json o'qishda xatolik: {e}")
    return set(DEFAULT_TOKENS)


def verify_bearer_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> str:
    """Authorization: Bearer <api_key> sarlavhasini tekshiradi."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Bearer token talab qilinadi")
    valid_tokens = load_tokens()
    if credentials.credentials not in valid_tokens:
        raise HTTPException(status_code=403, detail="Noto'g'ri API token")
    return credentials.credentials


def _cleanup_old_jobs() -> None:
    """Muddati o'tgan eski joblarni xotiradan tozalaydi."""
    now = time.time()
    expired = [
        job_id
        for job_id, job in jobs.items()
        if now - job["created_at"] > JOB_TTL_SECONDS
    ]
    for job_id in expired:
        jobs.pop(job_id, None)


async def _process_ocr_job(job_id: str, base64_body: str, mode: str, uppercase: bool) -> None:
    """Fon rejimida EasyOCR orqali rasmdan matn ajratib oladi."""
    try:
        text = await asyncio.to_thread(
            extract_text_from_base64,
            base64_body,
            mode=mode,
            uppercase=uppercase,
        )
        jobs[job_id]["status"] = "done"
        jobs[job_id]["result"] = text
        logger.info(f"Job {job_id} tayyor -> '{text}'")
    except Exception as e:
        jobs[job_id]["status"] = "error"
        jobs[job_id]["error"] = str(e)
        logger.error(f"Job {job_id} xatolik: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("EasyOCR modeli yuklanmoqda...")
    await asyncio.to_thread(get_reader)
    logger.info("EasyOCR modeli tayyor.")
    yield
    jobs.clear()


app = FastAPI(title="Local OCR API (XEvil Compatible)", lifespan=lifespan)


@app.post("/in.php", response_class=PlainTextResponse)
async def submit_captcha(
    request: Request,
    _token: str = Depends(verify_bearer_token),
):
    """Base64 rasmni qabul qiladi va XEvil formatida 'OK|<job_id>' qaytaradi."""
    content_type = request.headers.get("content-type", "").lower()
    raw_body = (await request.body()).decode("utf-8", errors="ignore")

    if "application/json" in content_type:
        try:
            payload = json.loads(raw_body) if raw_body else {}
        except json.JSONDecodeError:
            return PlainTextResponse("ERROR_INVALID_JSON", status_code=400)
        body = str(payload.get("body", ""))
        method = str(payload.get("method", "base64"))
        mode = str(payload.get("mode", "all"))
        uppercase = bool(payload.get("uppercase", False))
    else:
        parsed = parse_qs(raw_body, keep_blank_values=True)
        body = parsed.get("body", [""])[0]
        method = parsed.get("method", ["base64"])[0]
        mode = parsed.get("mode", ["all"])[0]
        uppercase = parsed.get("uppercase", ["false"])[0].lower() in ("1", "true", "yes")

    if method != "base64":
        return PlainTextResponse("ERROR_METHOD_NOT_SUPPORTED", status_code=400)
    if not body or not body.strip():
        return PlainTextResponse("ERROR_ZERO_CAPTCHA_FILESIZE", status_code=400)

    _cleanup_old_jobs()
    job_id = uuid.uuid4().hex[:16]
    jobs[job_id] = {
        "status": "pending",
        "result": "",
        "created_at": time.time(),
    }
    asyncio.create_task(_process_ocr_job(job_id, body.strip(), mode, uppercase))
    return PlainTextResponse(f"OK|{job_id}")


@app.get("/res.php", response_class=PlainTextResponse)
async def get_captcha_result(
    id: str = Query(...),
    action: str = Query("get"),
    _token: str = Depends(verify_bearer_token),
):
    """Job ID bo'yicha natijani tekshiradi: tayyor bo'lsa 'OK|<natija>' qaytaradi."""
    if action != "get":
        return PlainTextResponse("ERROR_WRONG_ACTION", status_code=400)

    job = jobs.get(id)
    if not job:
        return PlainTextResponse("ERROR_NO_SUCH_CAPCHA_ID", status_code=404)

    status = job["status"]
    if status == "pending":
        return PlainTextResponse("CAPCHA_NOT_READY")
    if status == "error":
        return PlainTextResponse("ERROR_CAPTCHA_UNSOLVABLE")

    result = job.get("result", "")
    if not result:
        return PlainTextResponse("ERROR_CAPTCHA_UNSOLVABLE")
    return PlainTextResponse(f"OK|{result}")


@app.get("/health")
async def health():
    return {"status": "ok", "active_jobs": len(jobs)}


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("OCR_PORT", "9989"))
    uvicorn.run(app, host="127.0.0.1", port=port)
