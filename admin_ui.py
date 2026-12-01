# -*- coding: utf-8 -*-
"""
Azaboi Turnstile Solver - UI Module
Provides responsive, modern dark-themed interfaces for:
1. Public Documentation & Quickstart (/)
2. Admin Login (/admin)
3. Admin Token Management Dashboard (/admin)
"""

def render_home_page() -> str:
    return """<!DOCTYPE html>
<html lang="uz">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Azaboi Cloudflare Turnstile Solver API</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #090d16;
            --card-bg: #111827;
            --card-border: #1f2937;
            --primary: #3b82f6;
            --primary-hover: #2563eb;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --code-bg: #030712;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
            background-color: var(--bg);
            color: var(--text-main);
            min-height: 100vh;
            line-height: 1.6;
        }
        .container {
            max-width: 1080px;
            margin: 0 auto;
            padding: 0 24px;
        }
        /* Navbar */
        header {
            border-bottom: 1px solid var(--card-border);
            background: rgba(17, 24, 39, 0.85);
            backdrop-filter: blur(12px);
            position: sticky;
            top: 0;
            z-index: 50;
        }
        .nav-inner {
            display: flex;
            align-items: center;
            justify-content: space-between;
            height: 72px;
        }
        .brand {
            display: flex;
            align-items: center;
            gap: 12px;
            text-decoration: none;
            color: var(--text-main);
            font-weight: 800;
            font-size: 1.25rem;
        }
        .brand-badge {
            background: linear-gradient(135deg, #3b82f6, #8b5cf6);
            color: white;
            padding: 4px 8px;
            border-radius: 6px;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.5px;
        }
        .nav-links {
            display: flex;
            align-items: center;
            gap: 16px;
        }
        .nav-btn {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 8px 16px;
            border-radius: 8px;
            font-size: 0.9rem;
            font-weight: 600;
            text-decoration: none;
            transition: all 0.2s;
        }
        .nav-btn-ghost {
            color: var(--text-muted);
            border: 1px solid var(--card-border);
        }
        .nav-btn-ghost:hover {
            color: var(--text-main);
            background: var(--card-border);
        }
        .nav-btn-primary {
            background: var(--primary);
            color: white;
        }
        .nav-btn-primary:hover {
            background: var(--primary-hover);
            transform: translateY(-1px);
        }

        /* Hero */
        .hero {
            padding: 60px 0 40px;
            text-align: center;
        }
        .status-pill {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            background: rgba(16, 185, 129, 0.12);
            color: var(--success);
            border: 1px solid rgba(16, 185, 129, 0.3);
            padding: 6px 14px;
            border-radius: 9999px;
            font-size: 0.85rem;
            font-weight: 600;
            margin-bottom: 24px;
        }
        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: var(--success);
            box-shadow: 0 0 10px var(--success);
        }
        .hero h1 {
            font-size: 2.75rem;
            font-weight: 800;
            line-height: 1.2;
            margin-bottom: 16px;
            background: linear-gradient(135deg, #ffffff 40%, #94a3b8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero p {
            font-size: 1.15rem;
            color: var(--text-muted);
            max-width: 680px;
            margin: 0 auto 32px;
        }
        .feature-chips {
            display: flex;
            justify-content: center;
            flex-wrap: wrap;
            gap: 12px;
            margin-bottom: 48px;
        }
        .chip {
            background: rgba(31, 41, 55, 0.6);
            border: 1px solid var(--card-border);
            padding: 6px 14px;
            border-radius: 8px;
            font-size: 0.85rem;
            color: var(--text-main);
            font-weight: 500;
        }

        /* Card Section */
        .card {
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 16px;
            padding: 28px;
            margin-bottom: 32px;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
        }
        .card-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 20px;
            padding-bottom: 14px;
            border-bottom: 1px solid var(--card-border);
        }
        .card-title {
            font-size: 1.35rem;
            font-weight: 700;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        /* Steps */
        .steps-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
            gap: 20px;
            margin-bottom: 24px;
        }
        .step-box {
            background: rgba(15, 23, 42, 0.6);
            border: 1px solid var(--card-border);
            border-radius: 12px;
            padding: 20px;
            position: relative;
        }
        .step-num {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 28px;
            height: 28px;
            border-radius: 50%;
            background: var(--primary);
            color: white;
            font-weight: 800;
            font-size: 0.85rem;
            margin-bottom: 12px;
        }
        .step-title {
            font-size: 1.05rem;
            font-weight: 700;
            margin-bottom: 8px;
        }
        .step-desc {
            font-size: 0.9rem;
            color: var(--text-muted);
        }

        /* Table */
        .param-table {
            width: 100%;
            border-collapse: collapse;
            margin: 16px 0;
            font-size: 0.95rem;
        }
        .param-table th, .param-table td {
            padding: 12px 16px;
            text-align: left;
            border-bottom: 1px solid var(--card-border);
        }
        .param-table th {
            background: rgba(15, 23, 42, 0.8);
            color: var(--text-muted);
            font-weight: 600;
            text-transform: uppercase;
            font-size: 0.8rem;
            letter-spacing: 0.5px;
        }
        .badge-req {
            background: rgba(239, 68, 68, 0.2);
            color: #f87171;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 700;
        }
        .badge-opt {
            background: rgba(148, 163, 184, 0.2);
            color: #cbd5e1;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
        }

        /* Code tabs */
        .tabs-header {
            display: flex;
            gap: 8px;
            border-bottom: 1px solid var(--card-border);
            margin-bottom: 16px;
            overflow-x: auto;
        }
        .tab-btn {
            background: none;
            border: none;
            color: var(--text-muted);
            font-family: inherit;
            font-size: 0.9rem;
            font-weight: 600;
            padding: 10px 16px;
            cursor: pointer;
            border-bottom: 2px solid transparent;
            transition: all 0.2s;
            white-space: nowrap;
        }
        .tab-btn.active {
            color: var(--primary);
            border-bottom-color: var(--primary);
        }
        .tab-content {
            display: none;
            position: relative;
        }
        .tab-content.active {
            display: block;
        }
        .code-block {
            background: var(--code-bg);
            border: 1px solid var(--card-border);
            border-radius: 10px;
            padding: 20px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.88rem;
            overflow-x: auto;
            color: #e2e8f0;
            position: relative;
        }
        .copy-btn {
            position: absolute;
            top: 12px;
            right: 12px;
            background: rgba(31, 41, 55, 0.8);
            border: 1px solid var(--card-border);
            color: var(--text-muted);
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 0.75rem;
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            gap: 6px;
            font-family: inherit;
        }
        .copy-btn:hover {
            color: white;
            background: var(--primary);
        }

        /* Banner */
        .admin-banner {
            background: linear-gradient(135deg, rgba(59, 130, 246, 0.15), rgba(139, 92, 246, 0.15));
            border: 1px solid rgba(59, 130, 246, 0.3);
            border-radius: 14px;
            padding: 24px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-top: 40px;
            gap: 20px;
            flex-wrap: wrap;
        }
        footer {
            text-align: center;
            padding: 40px 0;
            color: var(--text-muted);
            font-size: 0.9rem;
            border-top: 1px solid var(--card-border);
            margin-top: 60px;
        }
    </style>
</head>
<body>

    <header>
        <div class="container nav-inner">
            <a href="/" class="brand">
                <span>🛡️ Azaboi Solver</span>
                <span class="brand-badge">v2.2.0</span>
            </a>
            <div class="nav-links">
                <a href="/docs" class="nav-btn nav-btn-ghost">📖 Scalar Docs</a>
                <a href="/admin" class="nav-btn nav-btn-primary">🔐 Admin Panel</a>
            </div>
        </div>
    </header>

    <div class="container">
        <!-- Hero -->
        <section class="hero">
            <div class="status-pill">
                <div class="status-dot"></div>
                <span>Server Ishlamoqda • 5 ta Parallel Brauzer Faol</span>
            </div>
            <h1>Cloudflare Turnstile Solver API</h1>
            <p>FLEYN boti, Telegram giveawaylari va har qanday vebsaytlar uchun Cloudflare Turnstile kapchalarini to'liq avtomatlashtirilgan tarzda yechuvchi yuqori tezlikdagi API xizmati.</p>
            <div class="feature-chips">
                <div class="chip">⚡ Parallel 5 Global Brauzer</div>
                <div class="chip">🔒 Bearer Token bilan Himoyalangan</div>
                <div class="chip">⏱️ O'rtacha 7-15s da yechish</div>
                <div class="chip">🎯 FLEYN action va cData qo'llab-quvvatlaydi</div>
            </div>
        </section>

        <!-- Quickstart -->
        <section class="card">
            <div class="card-header">
                <div class="card-title">🚀 Tezkor Boshlash (3 ta oddiy qadam)</div>
            </div>
            <div class="steps-grid">
                <div class="step-box">
                    <div class="step-num">1</div>
                    <div class="step-title">Token Oling</div>
                    <div class="step-desc"><a href="/admin" style="color:var(--primary);text-decoration:none;font-weight:600;">Admin panelga</a> kiring (yoki @Azaboi ga yozing) va o'zingizga Bearer token generatsiya qiling.</div>
                </div>
                <div class="step-box">
                    <div class="step-num">2</div>
                    <div class="step-title">POST So'rov Yuboring</div>
                    <div class="step-desc"><code>/turnstile</code> manziliga <code>sitekey</code> va <code>url</code> parametrlarini yuboring. Headerda tokeningizni uzating.</div>
                </div>
                <div class="step-box">
                    <div class="step-num">3</div>
                    <div class="step-title">Tokenni Oling</div>
                    <div class="step-desc">API bir necha soniyada tayyor <code>token</code> qaytaradi. Shu tokenni botingizga yoki saytga muhrlab yuborasiz!</div>
                </div>
            </div>
        </section>

        <!-- API Specs -->
        <section class="card">
            <div class="card-header">
                <div class="card-title">📡 API Parametrlari</div>
                <span style="font-family:'JetBrains Mono',monospace;font-size:0.85rem;color:var(--primary);background:rgba(59,130,246,0.1);padding:4px 10px;border-radius:6px;">POST /turnstile</span>
            </div>
            <p style="color:var(--text-muted);margin-bottom:14px;font-size:0.95rem;">
                <strong>Majburiy Headerlar:</strong><br>
                <code>Authorization: Bearer SIZNING_TOKENINGIZ</code><br>
                <code>Content-Type: application/json</code>
            </p>
            <table class="param-table">
                <thead>
                    <tr>
                        <th>Parametr</th>
                        <th>Turi</th>
                        <th>Holati</th>
                        <th>Tavsif</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><code>sitekey</code></td>
                        <td>string</td>
                        <td><span class="badge-req">Majburiy</span></td>
                        <td>Cloudflare Turnstile sayt kaliti (masalan: <code>0x4AAAAAA...</code>)</td>
                    </tr>
                    <tr>
                        <td><code>url</code></td>
                        <td>string</td>
                        <td><span class="badge-req">Majburiy</span></td>
                        <td>Kapcha yuklanadigan sahifaning to'liq URL manzili</td>
                    </tr>
                    <tr>
                        <td><code>action</code></td>
                        <td>string</td>
                        <td><span class="badge-opt">Ixtiyoriy</span></td>
                        <td>Maxsus harakat nomi (FLEYN giveaway boti uchun <code>"join"</code>)</td>
                    </tr>
                    <tr>
                        <td><code>cdata</code></td>
                        <td>string</td>
                        <td><span class="badge-opt">Ixtiyoriy</span></td>
                        <td>Foydalanuvchi akkauntining maxsus heshi (FLEYN giveaway uchun)</td>
                    </tr>
                </tbody>
            </table>
        </section>

        <!-- Code Examples -->
        <section class="card">
            <div class="card-header">
                <div class="card-title">💻 Ishlatish Uchun Tayyor Kodlar</div>
            </div>
            <div class="tabs-header">
                <button class="tab-btn active" onclick="switchTab('tab-python')">Python (requests)</button>
                <button class="tab-btn" onclick="switchTab('tab-aiohttp')">Python (aiohttp - Asinxron)</button>
                <button class="tab-btn" onclick="switchTab('tab-curl')">cURL</button>
                <button class="tab-btn" onclick="switchTab('tab-node')">Node.js / JS</button>
            </div>

            <!-- Tab 1: Python requests -->
            <div id="tab-python" class="tab-content active">
                <button class="copy-btn" onclick="copyCode(this, 'code-python')">📋 Nusxalash</button>
                <pre class="code-block" id="code-python">import requests

API_URL = "http://127.0.0.1:9988/turnstile"  # yoki sizning Cloudflare Tunnel linkingiz
AUTH_TOKEN = "xxxxxxxxxxxxxxxxxxxx"  # Admin panelda olingan tokeningiz

payload = {
    "sitekey": "0x4AAAAAAA2AVdjVXiMwY1g-",
    "url": "https://giveaway-site.com/join",
    "action": "join",       # maxsus botlar uchun (agar bo'lsa)
    "cdata": "giveaway-mvzhi7xn-..." # Maxsus hesh (agar bo'lsa)
}

headers = {
    "Authorization": f"Bearer {AUTH_TOKEN}",
    "Content-Type": "application/json"
}

print("Kapcha yechilmoqda, iltimos kuting...")
response = requests.post(API_URL, json=payload, headers=headers)
data = response.json()

if data.get("status") == "success":
    cf_token = data.get("token")
    print("Muvaffaqiyatli!")
    print(f"Yechilgan Token: {cf_token}")
    print(f"Ketgan vaqt: {data.get('elapsed_time_seconds')}s")
else:
    print(f"Xatolik: {data.get('reason')}")</pre>
            </div>

            <!-- Tab 2: Python aiohttp -->
            <div id="tab-aiohttp" class="tab-content">
                <button class="copy-btn" onclick="copyCode(this, 'code-aiohttp')">📋 Nusxalash</button>
                <pre class="code-block" id="code-aiohttp">import asyncio
import aiohttp

async def solve():
    API_URL = "http://127.0.0.1:9988/turnstile"
    AUTH_TOKEN = "xxxxxxxxxxxxxxxxxxxx"  # Admin panelda olingan tokeningiz

    payload = {
        "sitekey": "0x4AAAAAAA2AVdjVXiMwY1g-",
        "url": "https://giveaway-site.com/join",
        "action": "join",
        "cdata": "giveaway-mvzhi7xn-..."
    }
    headers = {
        "Authorization": f"Bearer {AUTH_TOKEN}",
        "Content-Type": "application/json"
    }

    async with aiohttp.ClientSession() as session:
        async with session.post(API_URL, json=payload, headers=headers) as resp:
            data = await resp.json()
            if data.get("status") == "success":
                print("Token:", data.get("token"))
            else:
                print("Xato:", data.get("reason"))

asyncio.run(solve())</pre>
            </div>

            <!-- Tab 3: cURL -->
            <div id="tab-curl" class="tab-content">
                <button class="copy-btn" onclick="copyCode(this, 'code-curl')">📋 Nusxalash</button>
                <pre class="code-block" id="code-curl">curl -X POST "http://127.0.0.1:9988/turnstile" \
  -H "Authorization: Bearer xxxxxxxxxxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "sitekey": "0x4AAAAAAA2AVdjVXiMwY1g-",
    "url": "https://giveaway-site.com/join",
    "action": "join",
    "cdata": "giveaway-mvzhi7xn-..."
  }'</pre>
            </div>

            <!-- Tab 4: Node.js -->
            <div id="tab-node" class="tab-content">
                <button class="copy-btn" onclick="copyCode(this, 'code-node')">📋 Nusxalash</button>
                <pre class="code-block" id="code-node">const axios = require('axios');

async function solveCaptcha() {
    const response = await axios.post('http://127.0.0.1:9988/turnstile', {
        sitekey: "0x4AAAAAAA2AVdjVXiMwY1g-",
        url: "https://giveaway-site.com/join",
        action: "join",
        cdata: "giveaway-mvzhi7xn-..."
    }, {
        headers: {
            'Authorization': 'Bearer xxxxxxxxxxxxxxxxxxxx',
            'Content-Type': 'application/json'
        }
    });

    console.log(response.data);
}

solveCaptcha();</pre>
            </div>
        </section>

        <!-- Response Example -->
        <section class="card">
            <div class="card-header">
                <div class="card-title">📦 Javob (Response) Formati</div>
            </div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:20px;">
                <div>
                    <h4 style="color:var(--success);margin-bottom:8px;">✓ Muvaffaqiyatli Javob (200 OK)</h4>
                    <pre class="code-block" style="color:#6ee7b7;">{
  "token": "0.4c9a81f3e7208b8b.bcf82e...",
  "status": "success",
  "reason": null,
  "elapsed_time_seconds": 9.24,
  "solver": "Azaboi (Windows - Fixed)",
  "assigned_browser": 2
}</pre>
                </div>
                <div>
                    <h4 style="color:var(--danger);margin-bottom:8px;">✗ Xatolik Holatidagi Javob</h4>
                    <pre class="code-block" style="color:#fca5a5;">{
  "token": null,
  "status": "failure",
  "reason": "Max attempts exceeded",
  "elapsed_time_seconds": 20.0,
  "solver": "Azaboi (Windows - Fixed)",
  "assigned_browser": 4
}</pre>
                </div>
            </div>
        </section>

        <!-- Admin Callout Banner -->
        <div class="admin-banner">
            <div>
                <h3 style="font-size:1.25rem;font-weight:700;margin-bottom:4px;">🛡️ Yangi Bearer Token kerakmi?</h3>
                <p style="color:var(--text-muted);font-size:0.95rem;">Admin panelga kiring, real vaqtda bir nechta mijozlar uchun tokenlar qo'shing va boshqaring!</p>
            </div>
            <a href="/admin" class="nav-btn nav-btn-primary" style="padding:12px 24px;font-size:1rem;">Admin Panelga Kirish →</a>
        </div>

        <footer>
            Crafted with precision by <strong>@Azaboi</strong> • High-Performance Cloudflare Turnstile Bypass Engine
        </footer>
    </div>

    <script>
        function switchTab(tabId) {
            document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
            document.getElementById(tabId).classList.add('active');
            event.target.classList.add('active');
        }

        function copyCode(btn, elementId) {
            const text = document.getElementById(elementId).innerText;
            navigator.clipboard.writeText(text);
            const orig = btn.innerText;
            btn.innerText = "✓ Nusxalandi!";
            btn.style.background = "#10b981";
            btn.style.color = "white";
            setTimeout(() => {
                btn.innerText = orig;
                btn.style.background = "";
                btn.style.color = "";
            }, 2000);
        }
    </script>
</body>
</html>"""


def render_admin_login(error_msg: str = None) -> str:
    err_html = f"""<div style="background:rgba(239,68,68,0.15);border:1px solid #ef4444;color:#fca5a5;padding:12px;border-radius:8px;margin-bottom:20px;font-size:0.9rem;">⚠️ {error_msg}</div>""" if error_msg else ""
    return f"""<!DOCTYPE html>
<html lang="uz">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kirish • Azaboi Admin Panel</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Plus Jakarta Sans', sans-serif; }}
        body {{
            background: #090d16;
            color: #f8fafc;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }}
        .login-card {{
            background: #111827;
            border: 1px solid #1f2937;
            border-radius: 20px;
            padding: 40px;
            width: 100%;
            max-width: 420px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.5);
        }}
        .brand-icon {{
            width: 60px;
            height: 60px;
            border-radius: 16px;
            background: linear-gradient(135deg, #3b82f6, #8b5cf6);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.75rem;
            margin: 0 auto 20px;
            box-shadow: 0 10px 20px rgba(59, 130, 246, 0.3);
        }}
        h2 {{ text-align: center; font-size: 1.5rem; font-weight: 800; margin-bottom: 8px; }}
        p.subtitle {{ text-align: center; color: #94a3b8; font-size: 0.9rem; margin-bottom: 28px; }}
        .form-group {{ margin-bottom: 20px; }}
        label {{ display: block; font-size: 0.85rem; font-weight: 600; color: #cbd5e1; margin-bottom: 8px; }}
        input {{
            width: 100%;
            padding: 12px 16px;
            background: #0b1120;
            border: 1px solid #1f2937;
            border-radius: 10px;
            color: white;
            font-size: 0.95rem;
            outline: none;
            transition: all 0.2s;
        }}
        input:focus {{ border-color: #3b82f6; box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.2); }}
        .submit-btn {{
            width: 100%;
            padding: 14px;
            background: #3b82f6;
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 1rem;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.2s;
            margin-top: 8px;
        }}
        .submit-btn:hover {{ background: #2563eb; transform: translateY(-1px); }}
        .back-link {{ text-align: center; margin-top: 24px; }}
        .back-link a {{ color: #94a3b8; text-decoration: none; font-size: 0.85rem; font-weight: 500; }}
        .back-link a:hover {{ color: #3b82f6; }}
    </style>
</head>
<body>
    <div class="login-card">
        <div class="brand-icon">🛡️</div>
        <h2>Admin Panelga Kirish</h2>
        <p class="subtitle">Bearer tokenlarni boshqarish tizimi</p>
        {err_html}
        <form method="POST" action="/admin/login">
            <div class="form-group">
                <label>Foydalanuvchi Nomi (Login)</label>
                <input type="text" name="username" placeholder="azaboi" required autofocus value="azaboi">
            </div>
            <div class="form-group">
                <label>Maxfiy Parol</label>
                <input type="password" name="password" placeholder="••••••••" required>
            </div>
            <button type="submit" class="submit-btn">Tizimga Kirish →</button>
        </form>
        <div class="back-link">
            <a href="/">← Bosh sahifaga qaytish</a>
        </div>
    </div>
</body>
</html>"""


def render_admin_dashboard(tokens: list, message: str = None) -> str:
    msg_html = f"""<div id="toast-banner" style="background:rgba(16,185,129,0.15);border:1px solid #10b981;color:#6ee7b7;padding:12px 18px;border-radius:10px;margin-bottom:24px;display:flex;align-items:center;justify-content:space-between;"><span>✓ {message}</span><button onclick="this.parentElement.remove()" style="background:none;border:none;color:#6ee7b7;cursor:pointer;font-size:1.1rem;">✕</button></div>""" if message else ""

    token_rows = ""
    for idx, t in enumerate(tokens, 1):
        token_rows += f"""
        <tr id="token-row-{idx}">
            <td style="color:#64748b;font-weight:700;">#{idx}</td>
            <td>
                <span class="token-code" id="token-val-{idx}">{t}</span>
            </td>
            <td>
                <span class="badge-active">● Faol</span>
            </td>
            <td style="text-align:right;">
                <button class="btn-copy" onclick="copyToken('{t}', this)">📋 Nusxalash</button>
                <button class="btn-del" onclick="deleteToken('{t}', 'token-row-{idx}')">🗑️ O'chirish</button>
            </td>
        </tr>
        """

    if not tokens:
        token_rows = """<tr><td colspan="4" style="text-align:center;padding:30px;color:#64748b;">Hozircha birorta ham token mavjud emas. Yuqoridagi panel orqali yangi token qo'shing.</td></tr>"""

    return f"""<!DOCTYPE html>
<html lang="uz">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin Dashboard • Azaboi Solver</title>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Plus Jakarta Sans', sans-serif; }}
        body {{
            background: #090d16;
            color: #f8fafc;
            min-height: 100vh;
            line-height: 1.6;
        }}
        .container {{ max-width: 1040px; margin: 0 auto; padding: 0 24px; }}
        header {{
            background: #111827;
            border-bottom: 1px solid #1f2937;
            padding: 16px 0;
            margin-bottom: 32px;
        }}
        .header-inner {{
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}
        .header-brand {{
            font-size: 1.25rem;
            font-weight: 800;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .btn {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 8px 16px;
            border-radius: 8px;
            font-size: 0.9rem;
            font-weight: 600;
            text-decoration: none;
            cursor: pointer;
            transition: all 0.2s;
            border: none;
        }}
        .btn-ghost {{ background: #1f2937; color: #94a3b8; }}
        .btn-ghost:hover {{ color: white; background: #374151; }}
        .btn-danger {{ background: rgba(239, 68, 68, 0.15); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.3); }}
        .btn-danger:hover {{ background: #ef4444; color: white; }}
        .btn-primary {{ background: #3b82f6; color: white; }}
        .btn-primary:hover {{ background: #2563eb; }}
        .btn-secondary {{ background: #475569; color: white; }}
        .btn-secondary:hover {{ background: #334155; }}

        /* Stats grid */
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 16px;
            margin-bottom: 28px;
        }}
        .stat-card {{
            background: #111827;
            border: 1px solid #1f2937;
            border-radius: 12px;
            padding: 20px;
        }}
        .stat-title {{ font-size: 0.85rem; font-weight: 600; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 6px; }}
        .stat-value {{ font-size: 1.75rem; font-weight: 800; color: white; }}

        /* Cards */
        .card {{
            background: #111827;
            border: 1px solid #1f2937;
            border-radius: 16px;
            padding: 28px;
            margin-bottom: 28px;
        }}
        .card-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 20px;
            padding-bottom: 12px;
            border-bottom: 1px solid #1f2937;
        }}
        .card-title {{ font-size: 1.25rem; font-weight: 700; }}

        /* Form elements */
        .input-row {{
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
        }}
        .token-input {{
            flex: 1;
            min-width: 280px;
            padding: 12px 16px;
            background: #090d16;
            border: 1px solid #1f2937;
            border-radius: 8px;
            color: white;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.95rem;
            outline: none;
        }}
        .token-input:focus {{ border-color: #3b82f6; }}

        /* Table */
        .token-table {{
            width: 100%;
            border-collapse: collapse;
        }}
        .token-table th, .token-table td {{
            padding: 14px 16px;
            border-bottom: 1px solid #1f2937;
            text-align: left;
            font-size: 0.9rem;
        }}
        .token-table th {{
            color: #94a3b8;
            font-size: 0.8rem;
            text-transform: uppercase;
            font-weight: 600;
        }}
        .token-code {{
            font-family: 'JetBrains Mono', monospace;
            background: #090d16;
            padding: 4px 8px;
            border-radius: 6px;
            border: 1px solid #1f2937;
            font-size: 0.85rem;
            color: #38bdf8;
            display: inline-block;
            max-width: 480px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }}
        .badge-active {{
            color: #10b981;
            background: rgba(16, 185, 129, 0.12);
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 700;
        }}
        .btn-copy {{
            background: rgba(59, 130, 246, 0.15);
            color: #60a5fa;
            border: 1px solid rgba(59, 130, 246, 0.3);
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 0.8rem;
            font-weight: 600;
            cursor: pointer;
            margin-right: 6px;
        }}
        .btn-copy:hover {{ background: #3b82f6; color: white; }}
        .btn-del {{
            background: rgba(239, 68, 68, 0.15);
            color: #f87171;
            border: 1px solid rgba(239, 68, 68, 0.3);
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 0.8rem;
            font-weight: 600;
            cursor: pointer;
        }}
        .btn-del:hover {{ background: #ef4444; color: white; }}

        /* Toast */
        #toast-notice {{
            position: fixed;
            bottom: 24px;
            right: 24px;
            background: #10b981;
            color: white;
            padding: 12px 20px;
            border-radius: 8px;
            font-weight: 700;
            box-shadow: 0 10px 20px rgba(0,0,0,0.4);
            display: none;
            z-index: 100;
            animation: fadeIn 0.3s;
        }}
        @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    </style>
</head>
<body>
    <header>
        <div class="container header-inner">
            <div class="header-brand">
                <span>🛡️ Azaboi Solver Admin</span>
            </div>
            <div style="display:flex;gap:12px;">
                <a href="/" class="btn btn-ghost">🏠 Bosh Sahifa</a>
                <a href="/admin/logout" class="btn btn-danger">🚪 Chiqish</a>
            </div>
        </div>
    </header>

    <div class="container">
        {msg_html}

        <!-- Stats -->
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-title">Faol Bearer Tokenlar</div>
                <div class="stat-value" id="tokens-count-val">{len(tokens)}</div>
            </div>
            <div class="stat-card">
                <div class="stat-title">Parallel Brauzerlar</div>
                <div class="stat-value" style="color:#10b981;">5 ta (Online)</div>
            </div>
            <div class="stat-card">
                <div class="stat-title">Server Port</div>
                <div class="stat-value" style="color:#60a5fa;">9988</div>
            </div>
        </div>

        <!-- Add Token Card -->
        <div class="card">
            <div class="card-header">
                <div class="card-title">➕ Yangi Bearer Token Qo'shish</div>
                <span style="font-size:0.85rem;color:#10b981;font-weight:600;">⚡ Real vaqtda (qayta ishga tushurmasdan)</span>
            </div>
            <p style="color:#94a3b8;font-size:0.9rem;margin-bottom:16px;">
                Ushbu yerda kiritilgan har qanday yangi token saqlangan zahoti <strong>darhol</strong> API tizimiga ulanadi va mijozlar shu zahoti foydalana oladi.
            </p>
            <div class="input-row">
                <input type="text" id="new-token-input" class="token-input" placeholder="Tokenni kiriting yoki tasodifiy generatsiya qiling...">
                <button type="button" class="btn btn-secondary" onclick="generateRandomToken()">🎲 Tasodifiy Yaratish</button>
                <button type="button" class="btn btn-primary" onclick="submitNewToken()">➕ Tokenni Saqlash</button>
            </div>
        </div>

        <!-- Token List Card -->
        <div class="card">
            <div class="card-header">
                <div class="card-title">🔑 Faol Bearer Tokenlar Ro'yxati</div>
            </div>
            <div style="overflow-x:auto;">
                <table class="token-table">
                    <thead>
                        <tr>
                            <th style="width:60px;">#</th>
                            <th>Bearer Token</th>
                            <th style="width:100px;">Holati</th>
                            <th style="width:200px;text-align:right;">Amallar</th>
                        </tr>
                    </thead>
                    <tbody id="tokens-tbody">
                        {token_rows}
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <div id="toast-notice"></div>

    <script>
        function showToast(text, isError = false) {{
            const t = document.getElementById('toast-notice');
            t.innerText = text;
            t.style.background = isError ? '#ef4444' : '#10b981';
            t.style.display = 'block';
            setTimeout(() => {{ t.style.display = 'none'; }}, 3000);
        }}

        function copyToken(token, btn) {{
            navigator.clipboard.writeText(token);
            const orig = btn.innerText;
            btn.innerText = "✓ Nusxalandi!";
            btn.style.background = "#10b981";
            btn.style.color = "white";
            showToast("Token clipboardga nusxalandi!");
            setTimeout(() => {{
                btn.innerText = orig;
                btn.style.background = "";
                btn.style.color = "";
            }}, 2000);
        }}

        function generateRandomToken() {{
            const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-';
            let res = '';
            for (let i = 0; i < 43; i++) {{
                res += chars.charAt(Math.floor(Math.random() * chars.length));
            }}
            document.getElementById('new-token-input').value = res;
            showToast("Tasodifiy token hosil qilindi! Saqlash tugmasini bosing.");
        }}

        async function submitNewToken() {{
            const input = document.getElementById('new-token-input');
            const token = input.value.trim();
            if (!token) {{
                alert("Iltimos, avval token kiriting!");
                return;
            }}
            try {{
                const res = await fetch('/admin/api/tokens/add', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ token: token }})
                }});
                const data = await res.json();
                if (res.ok) {{
                    input.value = '';
                    updateTokensTable(data.tokens);
                    showToast("✓ Token muvaffaqiyatli saqlandi va real vaqtda faollashdi!");
                }} else {{
                    alert(data.detail || "Xatolik yuz berdi");
                }}
            }} catch (err) {{
                alert("Serverga ulanishda xatolik: " + err);
            }}
        }}

        async function deleteToken(token, rowId) {{
            if (!confirm("Haqiqatan ham ushbu tokenni o'chirmoqchimisiz? Ushbu tokendan foydalanayotgan barcha mijozlar darhol to'xtatiladi.")) {{
                return;
            }}
            try {{
                const res = await fetch('/admin/api/tokens/delete', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ token: token }})
                }});
                const data = await res.json();
                if (res.ok) {{
                    updateTokensTable(data.tokens);
                    showToast("✓ Token o'chirildi va bloklandi!");
                }} else {{
                    alert(data.detail || "Xatolik yuz berdi");
                }}
            }} catch (err) {{
                alert("Serverga ulanishda xatolik: " + err);
            }}
        }}

        function updateTokensTable(tokens) {{
            const tbody = document.getElementById('tokens-tbody');
            const countEl = document.getElementById('tokens-count-val');
            countEl.innerText = tokens.length;

            if (!tokens || tokens.length === 0) {{
                tbody.innerHTML = '<tr><td colspan="4" style="text-align:center;padding:30px;color:#64748b;">Hozircha birorta ham token mavjud emas. Yuqoridagi panel orqali yangi token qo\\'shing.</td></tr>';
                return;
            }}

            let html = '';
            tokens.forEach((t, idx) => {{
                const rowNum = idx + 1;
                html += `
                <tr id="token-row-${{rowNum}}">
                    <td style="color:#64748b;font-weight:700;">#${{rowNum}}</td>
                    <td>
                        <span class="token-code">${{t}}</span>
                    </td>
                    <td>
                        <span class="badge-active">● Faol</span>
                    </td>
                    <td style="text-align:right;">
                        <button class="btn-copy" onclick="copyToken('${{t}}', this)">📋 Nusxalash</button>
                        <button class="btn-del" onclick="deleteToken('${{t}}', 'token-row-${{rowNum}}')">🗑️ O'chirish</button>
                    </td>
                </tr>
                `;
            }});
            tbody.innerHTML = html;
        }}
    </script>
</body>
</html>"""
