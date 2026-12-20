import concurrent.futures
import json
import os
import sys
import time
import requests

# Console UTF-8 sozlamasi (Windows konsoli uchun)
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# 1. Bearer tokenni avtomatik tarzda tokens.json dan yuklab olish
AUTH_TOKEN = os.environ.get("AUTH_TOKEN", "YOUR_AUTH_TOKEN")
if os.path.exists("tokens.json"):
    try:
        with open("tokens.json", "r", encoding="utf-8") as f:
            tokens_list = json.load(f)
            if tokens_list and len(tokens_list) > 0:
                AUTH_TOKEN = tokens_list[0]
    except Exception:
        pass

API_URL = "http://127.0.0.1:9988/turnstile"
sitekey = "1x00000000000000000000AA"
url = "https://challenges.cloudflare.com/turnstile/v0/api.js"
action = "join"
cdata = "test-giveaway-hash-demo"

if len(sys.argv) >= 3:
    sitekey = sys.argv[1]
    url = sys.argv[2]
    if len(sys.argv) >= 4:
        action = sys.argv[3]
    if len(sys.argv) >= 5:
        cdata = sys.argv[4]

payload = {
    "sitekey": sitekey,
    "url": url,
    "action": action,
    "cdata": cdata,
}

headers = {
    "Authorization": f"Bearer {AUTH_TOKEN}",
    "Content-Type": "application/json",
}

print("🚀 AZABOI CLOUDFLARE TURNSTILE SOLVER — 5 TALIK PARALEL SINOV SO'ROVI")
print("=" * 65)
print(f"📡 API Manzili:      {API_URL}")
print(f"🔑 Bearer Token:     {AUTH_TOKEN[:12]}...{AUTH_TOKEN[-6:]}")
print(f"🎯 Sitekey:          {payload['sitekey']}")
print(f"🌐 Sahifa URL:       {payload['url']}")
if payload.get("action"):
    print(f"⚡ Action:           {payload['action']}")
if payload.get("cdata"):
    print(f"📦 cData:            {payload['cdata']}")
print("=" * 65)


def send_request(request_id):
    """Bitta so'rovni yuborish va natijani qaytarish funksiyasi"""
    start_time = time.time()
    try:
        response = requests.post(API_URL, json=payload, headers=headers, timeout=90)
        total_elapsed = round(time.time() - start_time, 2)
        return {
            "id": request_id,
            "response": response,
            "elapsed": total_elapsed,
            "error": None,
        }
    except requests.exceptions.ConnectionError:
        return {
            "id": request_id,
            "response": None,
            "elapsed": 0,
            "error": "connection_error",
        }
    except Exception as e:
        return {
            "id": request_id,
            "response": None,
            "elapsed": 0,
            "error": str(e),
        }


# Asosiy parallel qism (5 ta oqim / ThreadPoolExecutor yordamida)
overall_start = time.time()

print("⏳ 5 ta so'rov parallel ravishda yuborilmoqda...\n")

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    # 1 dan 5 gacha IDlar bilan 5 ta vazifa yaratamiz
    futures = [executor.submit(send_request, i) for i in range(1, 6)]

    for future in concurrent.futures.as_completed(futures):
        res_data = future.result()
        req_id = res_data["id"]
        response = res_data["response"]
        total_elapsed = res_data["elapsed"]
        error = res_data["error"]

        print(f"--- [So'rov #{req_id}] Natijasi ---")

        if error == "connection_error":
            print(f"❌ XATOLIK [#{req_id}]: Serverga ulanib bo'lmadi!")
            print(
                "Sabab: bypass.bat yoki app2.py ishga tushmagan bo'lishi mumkin."
            )
        elif error:
            print(f"❌ XATOLIK [#{req_id}]: {error}")
        elif response.status_code == 200:
            try:
                data = response.json()
                status = data.get("status")

                if status == "success":
                    token = data.get("token")
                    server_time = data.get(
                        "elapsed_time_seconds", total_elapsed
                    )
                    browser_num = data.get("assigned_browser", str(req_id))

                    print("🎉 TABRIKLAYMIZ! KAPCHA MUVAFFAQIYATLI YECHILDI! ✅")
                    print(f"⏱️  Server yechish vaqti:   {server_time} soniya")
                    print(f"⏱️  Umumiy so'rov vaqti:    {total_elapsed} soniya")
                    print(f"🖥️  Bajarilgan brauzer:    {browser_num} / 5")
                    print(f"📏 Token uzunligi:         {len(token)} belgi")
                    print(f"🔐 Olingan CF Token:       {token[:45]}...")
                else:
                    print("⚠️ KAPCHA YECHILMADI")
                    print(f"Sabab: {data.get('reason')}")
                    print(f"Ketgan vaqt: {total_elapsed} soniya")
            except Exception as e:
                print(
                    f"❌ JSON ni o'qishda xatolik [#{req_id}]: {e}, Matn: {response.text}"
                )
        elif response.status_code == 401:
            print("❌ 401 UNAUTHORIZED: Token noto'g'ri!")
            print(
                "Iltimos, tokens.json yoki /admin paneldan to'g'ri Bearer tokenni tekshiring."
            )
        else:
            print(
                f"❌ Server xatolik qaytardi [#{req_id}]: HTTP {response.status_code}"
            )
            print(f"Xabar: {response.text}")
        print("-" * 65)

overall_elapsed = round(time.time() - overall_start, 2)
print(f"\n🚀 Barcha 5 ta parallel so'rovlar yakunlandi! Umumiy vaqt: {overall_elapsed} soniya")