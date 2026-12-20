import os
import time
import asyncio
import logging
import html
import json
import secrets
from urllib.parse import urlparse
from datetime import datetime
from typing import Optional, Dict
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, ConfigDict
from scalar_fastapi import get_scalar_api_reference
from rich.console import Console

# UI Module for Home & Admin Panel
from admin_ui import render_home_page, render_admin_login, render_admin_dashboard

# Prevent browserforge from re-downloading model files on every startup
try:
    import browserforge.download
    browserforge.download.IsDownloaded = lambda **flags: True
except Exception:
    pass

from camoufox.async_api import AsyncCamoufox  # Windows uchun Camoufox

console = Console()

if not os.path.exists("logs"):
    os.makedirs("logs")

def setup_azaboi_logger():
    log_filename = f"logs/solver-{datetime.now().strftime('%Y-%m-%d-%H-%M')}.txt"
    logger_azaboi = logging.getLogger("Azaboi_TurnstileSolver")
    logger_azaboi.setLevel(logging.INFO)
    handler_azaboi = logging.FileHandler(log_filename)
    formatter_azaboi = logging.Formatter("%(asctime)s [Azaboi-Solver] %(levelname)s: %(message)s")
    handler_azaboi.setFormatter(formatter_azaboi)
    logger_azaboi.addHandler(handler_azaboi)
    return logger_azaboi

logger = setup_azaboi_logger()

# Azaboi Authentication Configuration - Real-time tokens from tokens.json
TOKENS_FILE = "tokens.json"
DEFAULT_TOKENS = [
    os.environ.get("AUTH_TOKEN", "YOUR_AUTH_TOKEN")
]

def load_auth_tokens() -> list:
    if os.path.exists(TOKENS_FILE):
        try:
            with open(TOKENS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list) and data:
                    return data
        except Exception as e:
            logger.error(f"Azaboi - Error loading tokens.json: {e}")
    save_auth_tokens(DEFAULT_TOKENS)
    return list(DEFAULT_TOKENS)

def save_auth_tokens(tokens: list):
    try:
        with open(TOKENS_FILE, "w", encoding="utf-8") as f:
            json.dump(tokens, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Azaboi - Error saving tokens.json: {e}")

AZABOI_AUTH_TOKENS = load_auth_tokens()

# Admin Credentials & Session Management
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "changeme")
ADMIN_SESSIONS = set()

def is_admin_authenticated(request: Request) -> bool:
    session_id = request.cookies.get("azaboi_admin_session")
    return bool(session_id and session_id in ADMIN_SESSIONS)

security_azaboi = HTTPBearer()


class AzaboiTurnstileError(Exception):
    pass


class AzaboiFreeTurnstileSolver:
    HTML_TEMPLATE_AZABOI = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1.0" />
            <title>Azaboi Turnstile Solver</title>
            <script
                src="https://challenges.cloudflare.com/turnstile/v0/api.js?onload=onloadTurnstileCallback"
                async=""
                defer=""
            ></script>
        </head>
        <body>
            <!-- cf turnstile -->
        </body>
        </html>
    """

    def __init__(self, headless_azaboi: bool = True):
        self.headless_azaboi = headless_azaboi
        self.total_attempts_azaboi = 0
        self.successful_solves_azaboi = 0

    async def setup_azaboi_page(
        self, 
        browser, 
        url_azaboi: str, 
        sitekey_azaboi: str,
        action_azaboi: Optional[str] = None,
        cdata_azaboi: Optional[str] = None
    ):
        page_azaboi = await browser.new_page()
        url_with_slash_azaboi = url_azaboi + "/" if not url_azaboi.endswith("/") else url_azaboi
        
        extra_attrs = []
        if action_azaboi:
            extra_attrs.append(f'data-action="{html.escape(action_azaboi, quote=True)}"')
        if cdata_azaboi:
            extra_attrs.append(f'data-cdata="{html.escape(cdata_azaboi, quote=True)}"')
        
        attrs_str = " " + " ".join(extra_attrs) if extra_attrs else ""
        turnstile_div_azaboi = f'<div class="cf-turnstile" data-sitekey="{sitekey_azaboi}"{attrs_str}></div>'
        page_data_azaboi = self.HTML_TEMPLATE_AZABOI.replace(
            "<!-- cf turnstile -->",
            turnstile_div_azaboi
        )
        
        await page_azaboi.route(url_with_slash_azaboi, lambda route: route.fulfill(body=page_data_azaboi, status=200))
        await page_azaboi.goto(url_with_slash_azaboi, timeout=20000)  # 15 soniya timeout
        return page_azaboi

    async def get_azaboi_turnstile_response(self, page_azaboi, max_attempts_azaboi: int = 20):  # Kamaytirildi
        """
        Simple token extraction - Azaboi fast strategy
        Based on original code performance
        """
        for attempt_azaboi in range(max_attempts_azaboi):
            turnstile_value_azaboi = await page_azaboi.eval_on_selector(
                "[name=cf-turnstile-response]",
                "el => el.value"
            )
            
            if turnstile_value_azaboi:
                console.print(f"[green]✓ Token acquired (Azaboi attempt {attempt_azaboi + 1})[/green]")
                logger.info(f"azaboi - Token extracted on attempt {attempt_azaboi + 1}")
                return turnstile_value_azaboi
            else:
                await page_azaboi.evaluate(
                    "document.querySelector('.cf-turnstile').style.width = '70px'"
                )
                await page_azaboi.click(".cf-turnstile")
                await asyncio.sleep(0.2)  # Qisqartirildi
        
        console.print(f"[red]✗ Token extraction failed after {max_attempts_azaboi} attempts (Azaboi)[/red]")
        logger.error(f"Azaboi - Max attempts reached: {max_attempts_azaboi}")
        return None

    async def solve_azaboi_turnstile(
        self, 
        sitekey_azaboi: str, 
        url_azaboi: str, 
        browser,
        action_azaboi: Optional[str] = None,
        cdata_azaboi: Optional[str] = None
    ) -> dict:
        """
        Solve with reused browser and new page - Azaboi updated method
        """
        try:
            console.print("[green]✓ New page created in reused browser[/green]")
            page_azaboi = await self.setup_azaboi_page(
                browser, 
                url_azaboi, 
                sitekey_azaboi,
                action_azaboi=action_azaboi,
                cdata_azaboi=cdata_azaboi
            )
            token_azaboi = await self.get_azaboi_turnstile_response(page_azaboi)
            
            result_azaboi = {
                "token": token_azaboi,
                "status": "success" if token_azaboi else "failure",
                "reason": None if token_azaboi else "Max attempts exceeded"
            }
            
            await page_azaboi.close()
            console.print("[green]✓ Page closed[/green]")
            
            if token_azaboi:
                console.print(f"[bold green]✓ SUCCESS (Azaboi)[/bold green]")
                logger.info(f"azaboi - Token solved successfully")
            else:
                console.print(f"[yellow]⚠ No token (Azaboi)[/yellow]")
                logger.warning(f"Azaboi - Failed to get token")
            
            return result_azaboi
            
        except Exception as e_azaboi:
            console.print(f"[red]✗ Azaboi Solve error: {str(e_azaboi)}[/red]")
            logger.error(f"Azaboi - Solve exception: {str(e_azaboi)}")
            return {
                "token": None,
                "status": "failure",
                "reason": str(e_azaboi)
            }


class AzaboiFreeTurnstileNanogram:
    def __init__(self):
        console.print("[blue]Initializing Azaboi Solver Engine (azaboi on Windows - Fixed)[/blue]")
        self.solver_azaboi = AzaboiFreeTurnstileSolver(headless_azaboi=True)  # Headless=True for Windows
        logger.info("Azaboi - Nanogram solver initialized")

    async def solve_azaboi_turnstile(
        self, 
        sitekey_azaboi: str, 
        url_azaboi: str, 
        browser,
        action_azaboi: Optional[str] = None,
        cdata_azaboi: Optional[str] = None
    ):
        """
        Wrapper method - Azaboi
        Returns result without timing (timing done in endpoint)
        """
        try:
            console.print(f"[cyan]→ Azaboi Request: {url_azaboi[:50]}...[/cyan]")
            result_azaboi = await self.solver_azaboi.solve_azaboi_turnstile(
                sitekey_azaboi=sitekey_azaboi, 
                url_azaboi=url_azaboi, 
                browser=browser,
                action_azaboi=action_azaboi,
                cdata_azaboi=cdata_azaboi
            )
            return result_azaboi
        except Exception as e_azaboi:
            logger.error(f"azaboi - Solve failed: {str(e_azaboi)}")
            raise AzaboiTurnstileError(f"Azaboi Solve error: {str(e_azaboi)}")


class AzaboiTurnstileRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "sitekey": "0x4AAAAAAA...",
                "url": "https://example.com",
                "action": "join",
                "cdata": "giveaway-..."
            }
        }
    )
    
    sitekey: str
    url: str
    action: Optional[str] = None
    cdata: Optional[str] = None
    cData: Optional[str] = None
    data: Optional[str] = None


solver_azaboi = AzaboiFreeTurnstileNanogram()


async def verify_azaboi_auth_token(credentials_azaboi: HTTPAuthorizationCredentials = Depends(security_azaboi)):
    """
    Token verification by Azaboi
    Validates Bearer token from request headers
    """
    token_azaboi = credentials_azaboi.credentials
    
    if token_azaboi not in AZABOI_AUTH_TOKENS:
        logger.warning(f"Azaboi - Unauthorized access attempt with token: {token_azaboi[:20]}...")
        console.print(f"[red]✗ Unauthorized access blocked by azaboi security[/red]")
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token. Contact @Azaboi for access.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    logger.info(f"azaboi - Authorized request with valid token")
    return token_azaboi


@asynccontextmanager
async def lifespan_azaboi(app: FastAPI):
    """
    Lifespan event handler - Azaboi implementation (5 global browsers for parallel processing)
    """
    browsers = None
    try:
        # Startup
        console.print("[bold blue]╔═══════════════════════════════════════════╗[/bold blue]")
        console.print("[bold blue]║   Turnstile Solver by Azaboi (Azaboi)     ║[/bold blue]")
        console.print("[bold blue]║   azaboi | Advanced CF Bypass             ║[/bold blue]")
        console.print("[bold blue]║   🔒 Token Authentication Enabled         ║[/bold blue]")
        console.print("[bold blue]║   ⚡ Parallel: 5 Global Browsers          ║[/bold blue]")
        console.print("[bold blue]╚═══════════════════════════════════════════╝[/bold blue]")
        logger.info("=" * 50)
        logger.info("Azaboi Turnstile Solver - Starting on Windows (Fixed) with 5 parallel browsers")
        logger.info(f"Azaboi Auth - {len(AZABOI_AUTH_TOKENS)} tokens configured")
        logger.info("=" * 50)
        
        # Launch 5 global browsers
        browsers = []
        for i in range(5):
            cm = AsyncCamoufox(
                os="windows",
                headless=True,
                humanize=False,
                block_images=False,
                locale="en-US"
            )
            browser = await cm.__aenter__()
            browsers.append(browser)
            console.print(f"[green]✓ Global browser {i+1}/5 launched for reuse[/green]")
            logger.info(f"Azaboi - Global browser {i+1} launched")
        
        app.state.browsers = browsers
        app.state.browser_index = 0
        console.print("[green]✓ All 5 global browsers ready for parallel requests[/green]")
        logger.info("Azaboi - All 5 global browsers launched")
        
        yield
        
    finally:
        # Shutdown
        if browsers:
            for i, browser in enumerate(browsers):
                await browser.__aexit__(None, None, None)
                console.print(f"[yellow]✓ Global browser {i+1} closed[/yellow]")
                logger.info(f"Azaboi - Global browser {i+1} closed")
        console.print("[yellow]Shutting down Azaboi Solver...[/yellow]")
        logger.info("Azaboi - Application shutdown initiated")
        logger.info("azaboi - Shutdown complete")


app = FastAPI(
    title="Advanced Turnstile Solver by Azaboi 🔒 (Windows - Fixed)",
    description="High-performance Cloudflare Turnstile bypass system | Crafted by azaboi | Token Auth: Contact @Azaboi",
    version="2.2.0",  # Updated for parallel support
    docs_url="/docs-default",
    lifespan=lifespan_azaboi
)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def home_page_azaboi():
    """
    Public Documentation and Quickstart guide
    """
    return HTMLResponse(render_home_page())


@app.get("/docs", include_in_schema=False)
async def docs_redirect_azaboi():
    """
    Interactive API Documentation (Scalar)
    """
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title=app.title,
    )


# ============================================================
# ADMIN PANEL ENDPOINTS (/admin) - REAL-TIME BEARER TOKEN MANAGEMENT
# ============================================================

@app.get("/admin", response_class=HTMLResponse, include_in_schema=False)
async def admin_page_azaboi(request: Request):
    """
    Admin Panel - Bearer Token Management
    """
    if is_admin_authenticated(request):
        return HTMLResponse(render_admin_dashboard(tokens=AZABOI_AUTH_TOKENS))
    return HTMLResponse(render_admin_login())


@app.post("/admin/login", include_in_schema=False)
async def admin_login_azaboi(request: Request):
    """
    Admin Login Handler (defaults: admin / changeme, override via env)
    """
    username = ""
    password = ""
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        try:
            data = await request.json()
            username = data.get("username", "")
            password = data.get("password", "")
        except Exception:
            pass
    else:
        form = await request.form()
        username = form.get("username", "")
        password = form.get("password", "")

    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        session_id = secrets.token_hex(24)
        ADMIN_SESSIONS.add(session_id)
        response = RedirectResponse(url="/admin", status_code=303)
        response.set_cookie(
            key="azaboi_admin_session",
            value=session_id,
            httponly=True,
            max_age=86400 * 7,  # 7 kun
            samesite="lax"
        )
        logger.info("Azaboi Admin - Tizimga muvaffaqiyatli kirildi")
        console.print("[bold green]✓ Admin panelga kirildi (azaboi)[/bold green]")
        return response
    else:
        logger.warning(f"Azaboi Admin - Noto'g'ri login/parol urinishi: {username}")
        console.print(f"[bold red]✗ Admin login xatosi: username={username}[/bold red]")
        return HTMLResponse(render_admin_login(error_msg="Noto'g'ri login yoki parol!"), status_code=401)


@app.get("/admin/logout", include_in_schema=False)
async def admin_logout_azaboi(request: Request):
    """
    Admin Logout Handler
    """
    session_id = request.cookies.get("azaboi_admin_session")
    if session_id in ADMIN_SESSIONS:
        ADMIN_SESSIONS.remove(session_id)
    response = RedirectResponse(url="/admin", status_code=303)
    response.delete_cookie(key="azaboi_admin_session")
    logger.info("Azaboi Admin - Tizimdan chiqildi")
    return response


@app.post("/admin/api/tokens/add", include_in_schema=False)
async def admin_api_add_token(request: Request):
    """
    Real-time Token Add API
    Yangi token qo'shilganda serverni qayta ishga tushurish shart emas!
    """
    if not is_admin_authenticated(request):
        raise HTTPException(status_code=403, detail="Ruxsat berilmagan. Avval tizimga kiring.")
    
    data = await request.json()
    new_token = (data.get("token") or "").strip()
    if not new_token:
        raise HTTPException(status_code=400, detail="Token bo'sh bo'lishi mumkin emas")
    
    if new_token not in AZABOI_AUTH_TOKENS:
        AZABOI_AUTH_TOKENS.append(new_token)
        save_auth_tokens(AZABOI_AUTH_TOKENS)
        logger.info(f"Azaboi Admin - Yangi Bearer token qo'shildi: {new_token[:15]}...")
        console.print(f"[green]✓ Yangi Bearer token qo'shildi va real vaqtda faollashdi: {new_token[:15]}...[/green]")
    
    return JSONResponse({"ok": True, "tokens": AZABOI_AUTH_TOKENS})


@app.post("/admin/api/tokens/delete", include_in_schema=False)
async def admin_api_delete_token(request: Request):
    """
    Real-time Token Delete API
    Token o'chirilganda u darhol bloklanadi.
    """
    if not is_admin_authenticated(request):
        raise HTTPException(status_code=403, detail="Ruxsat berilmagan. Avval tizimga kiring.")
    
    data = await request.json()
    del_token = (data.get("token") or "").strip()
    if not del_token:
        raise HTTPException(status_code=400, detail="Token ko'rsatilmadi")
    
    if del_token in AZABOI_AUTH_TOKENS:
        AZABOI_AUTH_TOKENS.remove(del_token)
        save_auth_tokens(AZABOI_AUTH_TOKENS)
        logger.info(f"Azaboi Admin - Bearer token o'chirildi: {del_token[:15]}...")
        console.print(f"[yellow]✓ Bearer token o'chirildi va darhol bloklandi: {del_token[:15]}...[/yellow]")
    
    return JSONResponse({"ok": True, "tokens": AZABOI_AUTH_TOKENS})


@app.get("/auth/verify")
async def verify_azaboi_token(token_azaboi: str = Depends(verify_azaboi_auth_token)):
    """
    Verify authentication token - Azaboi endpoint
    Returns token status and validity
    """
    return {
        "status": "valid",
        "message": "Token authenticated successfully by azaboi",
        "token_preview": f"{token_azaboi[:15]}...",
        "developer": "Azaboi"
    }


@app.get("/health")
async def health_check_azaboi():
    """
    Health check endpoint - No authentication required
    By: azaboi
    """
    return {
        "status": "online",
        "service": "Azaboi Turnstile Solver (Windows - Fixed)",
        "version": "2.2.0",
        "auth_required": True,
        "parallel_browsers": 5,
        "developer": "Azaboi"
    }


@app.post("/turnstile")
async def solve_turnstile_azaboi(
    request_azaboi: AzaboiTurnstileRequest,
    request: Request,
    token_azaboi: str = Depends(verify_azaboi_auth_token)
):
    browsers = request.app.state.browsers
    browser_index = getattr(request.app.state, 'browser_index', 0)
    selected_browser_index = browser_index % 5
    selected_browser = browsers[selected_browser_index]
    request.app.state.browser_index = browser_index + 1
    
    start_time_azaboi = time.time()
    
    try:
        action_val = request_azaboi.action
        cdata_val = request_azaboi.cdata or request_azaboi.cData or request_azaboi.data
        
        console.print(f"\n[bold cyan]{'='*60}[/bold cyan]")
        console.print(f"[cyan]NEW REQUEST (azaboi on Windows - Fixed)[/cyan]")
        console.print(f"[cyan]Auth Token: {token_azaboi[:15]}... ✓[/cyan]")
        console.print(f"[cyan]Sitekey: {request_azaboi.sitekey[:20]}...[/cyan]")
        console.print(f"[cyan]URL: {request_azaboi.url[:60]}...[/cyan]")
        if action_val:
            console.print(f"[cyan]Action: {action_val}[/cyan]")
        if cdata_val:
            console.print(f"[cyan]cData: {cdata_val[:30]}...[/cyan]")
        console.print(f"[cyan]Assigned Browser: {selected_browser_index + 1}/5[/cyan]")
        console.print(f"[bold cyan]{'='*60}[/bold cyan]\n")
        
        logger.info(f"Azaboi - New solve request: {request_azaboi.url} | Action: {action_val} | cData: {bool(cdata_val)} | Token: {token_azaboi[:15]}... | Browser: {selected_browser_index + 1}")
        
        # Parallel solve using assigned browser (no lock, fully concurrent)
        result_azaboi = await solver_azaboi.solve_azaboi_turnstile(
            sitekey_azaboi=request_azaboi.sitekey, 
            url_azaboi=request_azaboi.url,
            browser=selected_browser,
            action_azaboi=action_val,
            cdata_azaboi=cdata_val
        )
        
        # Retry logic removed: if no token, just skip and return failure
        
        elapsed_time_azaboi = round(time.time() - start_time_azaboi, 3)
        result_azaboi["elapsed_time_seconds"] = elapsed_time_azaboi
        result_azaboi["solver"] = "Azaboi (Windows - Fixed)"
        result_azaboi["assigned_browser"] = selected_browser_index + 1
        
        console.print(f"\n[bold green]{'='*60}[/bold green]")
        console.print(f"[green]RESPONSE (Azaboi)[/green]")
        console.print(f"[green]Status: {result_azaboi['status'].upper()}[/green]")
        console.print(f"[green]Time: {elapsed_time_azaboi}s[/green]")
        console.print(f"[green]Browser: {selected_browser_index + 1}/5[/green]")
        console.print(f"[bold green]{'='*60}[/bold green]\n")
        
        logger.info(f"azaboi - Solve completed: {result_azaboi['status']} in {elapsed_time_azaboi}s on browser {selected_browser_index + 1}")
        
        return result_azaboi
        
    except AzaboiTurnstileError as e_azaboi:
        elapsed_time_azaboi = round(time.time() - start_time_azaboi, 3)
        logger.error(f"Azaboi - Solve failed: {str(e_azaboi)}")
        raise HTTPException(status_code=500, detail=f"Azaboi Error: {str(e_azaboi)}")
    except Exception as e_azaboi:
        elapsed_time_azaboi = round(time.time() - start_time_azaboi, 3)
        logger.error(f"azaboi - Unexpected error: {str(e_azaboi)}")
        raise HTTPException(status_code=500, detail=f"Azaboi Internal error: {str(e_azaboi)}")


if __name__ == "__main__":
    import uvicorn
    console.print("[bold blue]Starting Azaboi Turnstile Solver API on Windows (Fixed) - Parallel Mode[/bold blue]")
    uvicorn.run(app, host="0.0.0.0", port=9988)