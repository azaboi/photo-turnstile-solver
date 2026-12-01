import os
import time
import asyncio
import logging
from datetime import datetime
from typing import Optional, Dict
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, ConfigDict
from scalar_fastapi import get_scalar_api_reference
from rich.console import Console
from camoufox.async_api import AsyncCamoufox  # Windows uchun Camoufox
from uuid import uuid4

console = Console()

# Azaboi Authentication Configuration - azaboi security
AZABOI_AUTH_TOKENS = [
    "2FQhLKaljDdRIF6XE7vCzgFoTboazW6ZuplRh_Wh7is"
]

# Temporary tokens usage tracking: token -> list of timestamps (for rate limiting)
tokens_usage: Dict[str, list[float]] = {}

# Global auto test usage tracking for unauthenticated requests
auto_usage: list[float] = []

security_azaboi = HTTPBearer(auto_error=False)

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

    async def setup_azaboi_page(self, browser, url_azaboi: str, sitekey_azaboi: str):
        page_azaboi = await browser.new_page()
        url_with_slash_azaboi = url_azaboi + "/" if not url_azaboi.endswith("/") else url_azaboi
        
        turnstile_div_azaboi = f'<div class="cf-turnstile" data-sitekey="{sitekey_azaboi}"></div>'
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

    async def solve_azaboi_turnstile(self, sitekey_azaboi: str, url_azaboi: str, browser) -> dict:
        """
        Solve with reused browser and new page - Azaboi updated method
        """
        try:
            console.print("[green]✓ New page created in reused browser[/green]")
            page_azaboi = await self.setup_azaboi_page(browser, url_azaboi, sitekey_azaboi)
            token_azaboi = await self.get_azaboi_turnstile_response(page_azaboi)
            
            result_azaboi = {
                "token": token_azaboi,
                "status": "success" if token_azaboi else "failure",
                "reason": "test" if token_azaboi else "Max attempts exceeded"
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

    async def solve_azaboi_turnstile(self, sitekey_azaboi: str, url_azaboi: str, browser):
        """
        Wrapper method - Azaboi
        Returns result without timing (timing done in endpoint)
        """
        try:
            console.print(f"[cyan]→ Azaboi Request: {url_azaboi[:50]}...[/cyan]")
            result_azaboi = await self.solver_azaboi.solve_azaboi_turnstile(sitekey_azaboi=sitekey_azaboi, url_azaboi=url_azaboi, browser=browser)
            return result_azaboi
        except Exception as e_azaboi:
            logger.error(f"azaboi - Solve failed: {str(e_azaboi)}")
            raise AzaboiTurnstileError(f"Azaboi Solve error: {str(e_azaboi)}")


class AzaboiTurnstileRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "sitekey": "0x4AAAAAAA2AVdjVXiMwY1g-",
                "url": "https://randomgodbot.com"
            }
        }
    )
    
    sitekey: str
    url: str


solver_azaboi = AzaboiFreeTurnstileNanogram()


async def verify_azaboi_auth_token(credentials_azaboi: Optional[HTTPAuthorizationCredentials] = Depends(security_azaboi)):
    """
    Token verification by Azaboi
    Validates Bearer token from request headers
    Supports fixed tokens (unlimited), manual temporary tokens (3 per minute), and auto-generated for unauthenticated test requests (3 per minute globally)
    """
    now = time.time()
    
    if credentials_azaboi is None:
        # Auto-generate for test requests without auth header
        auto_usage[:] = [ts for ts in auto_usage if now - ts < 60]
        if len(auto_usage) >= 3:
            logger.warning(f"Azaboi - Auto test rate limit exceeded")
            raise HTTPException(
                status_code=429,
                detail="Auto test rate limit exceeded: maximum 3 requests per minute. Use /generate-token for more or provide a valid token.",
                headers={"Retry-After": "60"},
            )
        auto_usage.append(now)
        
        token_azaboi = f"birmartalik-token-{uuid4().hex[:20]}"
        logger.info(f"azaboi - Auto-generated temp token for unauthenticated test: {token_azaboi[:20]}...")
        return token_azaboi, True  # True indicates auto-generated
    
    token_azaboi = credentials_azaboi.credentials
    
    if token_azaboi in AZABOI_AUTH_TOKENS:
        logger.info(f"azaboi - Authorized request with fixed token")
        return token_azaboi, False
    
    if not token_azaboi.startswith("birmartalik-token-"):
        logger.warning(f"Azaboi - Invalid token format: {token_azaboi[:20]}...")
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token format. Use /generate-token for temporary token or contact @Azaboi for fixed access.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if token_azaboi not in tokens_usage:
        tokens_usage[token_azaboi] = []
    
    # Prune timestamps older than 60 seconds
    tokens_usage[token_azaboi] = [ts for ts in tokens_usage[token_azaboi] if now - ts < 60]
    
    if len(tokens_usage[token_azaboi]) >= 3:
        logger.warning(f"Azaboi - Rate limit exceeded for temporary token: {token_azaboi[:20]}...")
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded: maximum 3 requests per minute per temporary token.",
            headers={"Retry-After": "60"},
        )
    
    tokens_usage[token_azaboi].append(now)
    logger.info(f"azaboi - Authorized temporary token request: {token_azaboi[:20]}...")
    return token_azaboi, False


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
        logger.info(f"Azaboi Auth - {len(AZABOI_AUTH_TOKENS)} fixed tokens configured")
        logger.info("Azaboi Auth - Temporary tokens enabled (3/min via /generate-token)")
        logger.info("Azaboi Auth - Auto-token generation for unauthenticated UI tests (3/min global)")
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
    description="High-performance Cloudflare Turnstile bypass system | Crafted by azaboi | Token Auth: Contact @Azaboi or use /generate-token for testing. UI tests auto-generate tokens (3/min).",
    version="2.2.2",  # Updated for auto-token
    docs_url="/docs-default",
    lifespan=lifespan_azaboi
)


@app.get("/", include_in_schema=False)
async def scalar_html_azaboi():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title=app.title,
    )


@app.get("/docs", include_in_schema=False)
async def docs_redirect_azaboi():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title=app.title,
    )

@app.get("/health")
async def health_check_azaboi():
    """
    Health check endpoint - No authentication required
    By: azaboi
    """
    return {
        "status": "online",
        "service": "Azaboi Turnstile Solver (Windows - Fixed)",
        "version": "2.2.2",
        "auth_required": True,
        "developer": "Azaboi"
    }


@app.post("/turnstile")
async def solve_turnstile_azaboi(
    request_azaboi: AzaboiTurnstileRequest,
    request: Request,
    auth_result: tuple = Depends(verify_azaboi_auth_token)
):
    token_azaboi, is_auto = auth_result
    browsers = request.app.state.browsers
    browser_index = getattr(request.app.state, 'browser_index', 0)
    selected_browser_index = browser_index % 5
    selected_browser = browsers[selected_browser_index]
    request.app.state.browser_index = browser_index + 1
    
    start_time_azaboi = time.time()
    
    try:
        console.print(f"\n[bold cyan]{'='*60}[/bold cyan]")
        console.print(f"[cyan]NEW REQUEST (azaboi on Windows - Fixed)[/cyan]")
        console.print(f"[cyan]Auth Token: {token_azaboi[:15]}... {'(Auto)' if is_auto else ''} ✓[/cyan]")
        console.print(f"[cyan]Sitekey: {request_azaboi.sitekey[:20]}...[/cyan]")
        console.print(f"[cyan]URL: {request_azaboi.url[:60]}...[/cyan]")
        console.print(f"[cyan]Assigned Browser: {selected_browser_index + 1}/5[/cyan]")
        console.print(f"[bold cyan]{'='*60}[/bold cyan]\n")
        
        logger.info(f"Azaboi - New solve request: {request_azaboi.url} | Token: {token_azaboi[:15]}... | Auto: {is_auto} | Browser: {selected_browser_index + 1}")
        
        # Parallel solve using assigned browser (no lock, fully concurrent)
        result_azaboi = await solver_azaboi.solve_azaboi_turnstile(
            sitekey_azaboi=request_azaboi.sitekey, 
            url_azaboi=request_azaboi.url,
            browser=selected_browser
        )
        
        # Retry logic removed: if no token, just skip and return failure
        
        elapsed_time_azaboi = round(time.time() - start_time_azaboi, 3)
        result_azaboi["solved_seconds"] = elapsed_time_azaboi
        result_azaboi["solver"] = "Azaboi (Windows - Fixed)"
        if is_auto:
            result_azaboi["message"] = "Auto-generated token used for this test request."
        
        console.print(f"\n[bold green]{'='*60}[/bold green]")
        console.print(f"[green]RESPONSE (Azaboi)[/green]")
        console.print(f"[green]Status: {result_azaboi['status'].upper()}[/green]")
        console.print(f"[green]Time: {elapsed_time_azaboi}s[/green]")
        console.print(f"[green]Browser: {selected_browser_index + 1}/5[/green]")
        console.print(f"[bold green]{'='*60}[/bold green]\n")
        
        logger.info(f"azaboi - Solve completed: {result_azaboi['status']} in {elapsed_time_azaboi}s on browser {selected_browser_index + 1} | Auto: {is_auto}")
        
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
    console.print("[bold blue]Starting Azaboi Turnstile Solver API on Windows (Fixed) - Parallel Mode with Auto-Tokens for Tests[/bold blue]")
    uvicorn.run(app, host="0.0.0.0", port=9988)