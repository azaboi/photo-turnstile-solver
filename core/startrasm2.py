import csv
import asyncio
import json
import os
import base64
import random
import aiohttp
import cv2
import numpy as np
from telethon import TelegramClient, errors
from telethon.tl.types import MessageMediaPhoto
from telethon.tl.functions.account import UpdateStatusRequest
from urllib.parse import parse_qs, urlparse

# ---------- Config ----------
API_ID = int(os.getenv('API_ID', '0'))
API_HASH = os.getenv('API_HASH', 'YOUR_TELEGRAM_API_HASH')
PHONE_CSV = 'phone.csv'
SESSIONS_DIR = 'sessions'
XEVIL_KEY_CSV = 'xevilkey.csv'
TOKENS_JSON = 'tokens.json'
OCR_API_URL = os.getenv('OCR_API_URL', 'http://127.0.0.1:9989')
SUCCESS_CSV = 'success.csv'
CONCURRENCY = 30
MESSAGE_WAIT = 5
CAPTCHA_WAIT = 3
MAX_CAPTCHA_RETRIES = 3          # <-- captcha uchun maksimal urinish


def parse_start_link(link: str) -> tuple[str, str]:
    parsed = urlparse(link.strip())
    bot = parsed.path.strip("/").split("/")[0]
    ref_id = parse_qs(parsed.query).get("start", [""])[0]
    return bot, ref_id


url = input("Havolani kiriting: ")
TARGET_BOT, TARGET_REF_ID = parse_start_link(url)

# ====================== LOCAL OCR API (XEVIL COMPATIBLE) ======================
async def img2txt(body, api_key):
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": f"Bearer {api_key}",
    }
    form_data = {"body": body, "method": "base64"}
    async with aiohttp.request("POST", f"{OCR_API_URL}/in.php", data=form_data, headers=headers) as response:
        response_data = await response.text()
        if '|' not in response_data:
            return None
        return response_data.split('|', 1)[1]

async def get_result(code, api_key):
    headers = {"Authorization": f"Bearer {api_key}"}
    params = {"id": code, 'action': 'get'}
    for _ in range(15):
        async with aiohttp.request("GET", f"{OCR_API_URL}/res.php", params=params, headers=headers) as response:
            response_data = await response.text()
            if 'OK|' in response_data:
                return response_data.split('|', 1)[1]
            await asyncio.sleep(1)
    return None

async def solve_captcha_with_xevil(image_path, api_key):
    try:
        with open(image_path, "rb") as f:
            base64_body = base64.b64encode(f.read()).decode("utf-8")
        result_code = await img2txt(base64_body, api_key)
        if not result_code:
            return None
        return await get_result(result_code, api_key)
    except Exception as e:
        print(f"❌ Local OCR xatolik: {e}")
        return None

# ====================== OPENCV ORQALI RANGNI ANIQLASH ======================
def detect_color_with_cv2(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    height, width, _ = hsv.shape
    center_crop = hsv[int(height*0.2):int(height*0.8), int(width*0.2):int(width*0.8)]

    lower_red1 = np.array([0, 100, 100])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([170, 100, 100])
    upper_red2 = np.array([180, 255, 255])

    lower_blue = np.array([100, 100, 100])
    upper_blue = np.array([140, 255, 255])

    lower_green = np.array([35, 100, 100])
    upper_green = np.array([85, 255, 255])

    lower_yellow = np.array([20, 100, 100])
    upper_yellow = np.array([35, 255, 255])

    lower_purple = np.array([140, 50, 50])
    upper_purple = np.array([170, 255, 255])

    mask_red = cv2.inRange(center_crop, lower_red1, upper_red1) + cv2.inRange(center_crop, lower_red2, upper_red2)
    mask_blue = cv2.inRange(center_crop, lower_blue, upper_blue)
    mask_green = cv2.inRange(center_crop, lower_green, upper_green)
    mask_yellow = cv2.inRange(center_crop, lower_yellow, upper_yellow)
    mask_purple = cv2.inRange(center_crop, lower_purple, upper_purple)

    color_counts = {
        "красный": cv2.countNonZero(mask_red),
        "синий": cv2.countNonZero(mask_blue),
        "зелёный": cv2.countNonZero(mask_green),
        "жёлтый": cv2.countNonZero(mask_yellow),
        "фиолетовый": cv2.countNonZero(mask_purple)
    }

    best_color = max(color_counts, key=color_counts.get)
    if color_counts[best_color] > 50:
        return best_color

    return None

# ====================== MA'LUMOTLARNI YUKLASH ======================
def load_xevil_key():
    if os.path.exists(TOKENS_JSON):
        try:
            with open(TOKENS_JSON, 'r', encoding='utf-8') as f:
                tokens = json.load(f)
                if isinstance(tokens, list) and tokens:
                    return str(tokens[0]).strip()
        except Exception as e:
            print(f"tokens.json o'qishda xato: {e}")
    try:
        with open(XEVIL_KEY_CSV, 'r', encoding='utf-8') as f:
            return str(next(csv.reader(f))[0].strip())
    except Exception as e:
        print(f"API kalitini o'qishda xato: {e}")
        return None

def load_success_for_current_giv():
    """Faqat HOZIRGI TARGET_REF_ID bo'yicha muvaffaqiyatli raqamlarni qaytaradi"""
    success = set()
    if not os.path.exists(SUCCESS_CSV):
        return success
    try:
        with open(SUCCESS_CSV, 'r', encoding='utf-8') as f:
            for row in csv.reader(f):
                if len(row) >= 2:
                    phone = row[0].strip().replace('+', '').replace(' ', '')
                    ref = row[1].strip()
                    if ref == TARGET_REF_ID:
                        success.add(phone)
    except Exception as e:
        print(f"success.csv o'qishda xato: {e}")
    return success

def save_success_phone(phone_norm):
    """Hozirgi REF_ID bilan birga saqlaydi"""
    try:
        existing = load_success_for_current_giv()
        if phone_norm in existing:
            return
        with open(SUCCESS_CSV, 'a', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([phone_norm, TARGET_REF_ID])
        print(f"✅ {phone_norm} success.csv ga saqlandi (GIV: {TARGET_REF_ID[:30]}...)")
    except Exception as e:
        print(f"success.csv yozishda xato: {e}")

async def check_success_status(client, bot_entity, phone_norm, min_msg_id=0):
    """Faqat joriy /start dan keyingi yangi bot xabarlarini tekshirish"""
    try:
        await asyncio.sleep(3.5)
        messages = await client.get_messages(bot_entity, limit=6, min_id=min_msg_id)
        for msg in messages:
            if not msg.text or msg.out:
                continue
            text = msg.text.lower()

            if "теперь вы участник" in text or "участник конкурса" in text or "вы стали участником" in text:
                print(f"🎉 {phone_norm}: Muvaffaqiyatli tanlovga qo'shildi!")
                save_success_phone(phone_norm)
                return True

            if "уже участвуете" in text or "уже являетесь участником" in text:
                print(f"⚠️ {phone_norm}: Bu akkaunt allaqachon SHU tanlovda qatnashmoqda.")
                save_success_phone(phone_norm)
                return True

            if "не подписаны на все необходимые каналы" in text or "перечитайте условия конкурса" in text:
                print(f"❌ {phone_norm}: Kerakli kanallarga obuna bo'lmagan!")
                print(f"   → {msg.text[:180]}...")
                return False

    except Exception as e:
        print(f"{phone_norm}: Holatni tekshirishda xato: {e}")
    return False

async def handle_captcha(client, bot_entity, phone_norm, api_key, min_msg_id=0):
    """Captcha yechish. Mos kelmasa → random tugma. Natija: True = success/already, False = yechilmadi"""
    try:
        await asyncio.sleep(CAPTCHA_WAIT)

        messages = await client.get_messages(bot_entity, limit=6, min_id=min_msg_id)
        captcha_msg = None

        for msg in messages:
            if msg.out:
                continue
            if msg.media and isinstance(msg.media, MessageMediaPhoto):
                captcha_msg = msg
                break
            if msg.photo:
                captcha_msg = msg
                break

        if not captcha_msg:
            print(f"{phone_norm}: Captcha rasmi topilmadi.")
            return await check_success_status(client, bot_entity, phone_norm, min_msg_id=min_msg_id)

        image_path = f"captcha_{phone_norm}.jpg"
        await client.download_media(captcha_msg, file=image_path)
        print(f"{phone_norm}: Captcha rasmi yuklandi -> {image_path}")

        markup = captcha_msg.reply_markup
        is_color_captcha = False
        if markup and hasattr(markup, 'rows'):
            for row in markup.rows:
                for button in row.buttons:
                    btn_txt = getattr(button, 'text', '').lower()
                    if any(c in btn_txt for c in ["красный", "синий", "зелёный", "жёлтый", "фиолетовый"]):
                        is_color_captcha = True
                        break

        solution = None
        if is_color_captcha:
            solution = detect_color_with_cv2(image_path)
            print(f"{phone_norm}: OpenCV rang aniqlash yechimi: {solution}")
        else:
            solution = await solve_captcha_with_xevil(image_path, api_key)
            if solution:
                solution = solution.strip().lower()
            print(f"{phone_norm}: XEvil raqamli yechimi: {solution}")

        try:
            os.remove(image_path)
        except Exception:
            pass

        clicked = False
        if markup and hasattr(markup, 'rows'):
            # 1. Aniq mos keladigan tugma
            for row_i, row in enumerate(markup.rows):
                for col_i, button in enumerate(row.buttons):
                    button_text = getattr(button, 'text', '').strip().lower()
                    if solution and (
                        solution == button_text
                        or (not is_color_captcha and (solution in button_text or button_text in solution))
                    ):
                        await captcha_msg.click(row_i, col_i)
                        print(f"{phone_norm}: Captcha inline tugmasi bosildi ('{button.text}')")
                        clicked = True
                        break
                if clicked:
                    break

            # 2. Mos kelmasa — random
            if not clicked:
                all_buttons = []
                for row_i, row in enumerate(markup.rows):
                    for col_i, button in enumerate(row.buttons):
                        all_buttons.append((row_i, col_i, button))

                if all_buttons:
                    row_i, col_i, button = random.choice(all_buttons)
                    await captcha_msg.click(row_i, col_i)
                    print(f"{phone_norm}: Mos kelmadi → RANDOM tugma bosildi ('{button.text}')")
                    clicked = True
                else:
                    print(f"{phone_norm}: Hech qanday inline tugma topilmadi.")

        if clicked:
            await asyncio.sleep(2.5)
            return await check_success_status(client, bot_entity, phone_norm, min_msg_id=min_msg_id)

        print(f"{phone_norm}: Captcha yechilmadi va tugma bosilmadi.")
        return False

    except Exception as e:
        print(f"{phone_norm}: Captcha ishlashda xato: {type(e).__name__}: {e}")
        return False

async def main_for_account(phone, api_key, success_set, semaphore=None):
    phone_norm = phone.strip().replace('+', '').replace(' ', '')

    if phone_norm in success_set:
        print(f"Skip {phone_norm} -> allaqachon SHU GIV da success")
        return

    if semaphore:
        await semaphore.acquire()

    client = None
    try:
        session_path = os.path.join(SESSIONS_DIR, phone_norm)
        if not os.path.exists(f'{session_path}.session'):
            print(f"Skip {phone_norm} -> no_session_file_found")
            return

        client = TelegramClient(session_path, API_ID, API_HASH)

        try:
            await client.connect()
            if not await client.is_user_authorized():
                print(f"Skip {phone_norm} -> invalid_session_file")
                return
            await client(UpdateStatusRequest(offline=False))
        except errors.FloodWaitError as e:
            print(f"Skip {phone_norm} -> FloodWait:{e.seconds}s")
            return
        except Exception as e:
            print(f"Skip {phone_norm} -> connect_error: {type(e).__name__}: {e}")
            return

        print(f"--- Process starting for: {phone_norm} ---")

        try:
            bot_entity = await client.get_entity(TARGET_BOT)
        except Exception as e:
            print(f"Skip {phone_norm} -> bot_resolve_failed: {e}")
            return

        # ========== 3 martagacha captcha retry ==========
        joined = False
        for attempt in range(1, MAX_CAPTCHA_RETRIES + 1):
            if attempt > 1:
                print(f"{phone_norm}: Captcha yechilmadi → {attempt}-urinish ( /start qayta yuborilmoqda )")
                try:
                    sent_msg = await client.send_message(bot_entity, f"/start {TARGET_REF_ID}")
                    start_msg_id = sent_msg.id
                    print(f"{phone_norm}: Sent /start {TARGET_REF_ID} (retry {attempt})")
                    await asyncio.sleep(MESSAGE_WAIT)
                except Exception as e:
                    print(f"{phone_norm}: retry send_start xato: {e}")
                    continue
            else:
                try:
                    sent_msg = await client.send_message(bot_entity, f"/start {TARGET_REF_ID}")
                    start_msg_id = sent_msg.id
                    print(f"{phone_norm}: Sent /start {TARGET_REF_ID} -> @{TARGET_BOT}")
                    await asyncio.sleep(MESSAGE_WAIT)
                except Exception as e:
                    print(f"Skip {phone_norm} -> send_start_failed: {e}")
                    return

            result = await handle_captcha(client, bot_entity, phone_norm, api_key, min_msg_id=start_msg_id)

            if result:
                joined = True
                break
            else:
                if attempt < MAX_CAPTCHA_RETRIES:
                    print(f"{phone_norm}: Urinish {attempt}/{MAX_CAPTCHA_RETRIES} muvaffaqiyatsiz, qayta uriniladi...")
                    await asyncio.sleep(2)
                else:
                    print(f"{phone_norm}: ❌ {MAX_CAPTCHA_RETRIES} marta urinishdan keyin ham captcha yechilmadi.")

        print(f"FINISHED: {phone_norm} {'(SUCCESS)' if joined else '(FAILED)'}")

    finally:
        if client:
            try:
                if client.is_connected():
                    await client.disconnect()
            except Exception:
                pass
        if semaphore:
            semaphore.release()

async def handle_tez(phlist, api_key, success_set):
    sem = asyncio.Semaphore(CONCURRENCY)
    tasks = [asyncio.create_task(main_for_account(phone, api_key, success_set, sem)) for phone in phlist]
    await asyncio.gather(*tasks)

def read_phones(csv_path):
    phones = []
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            for row in csv.reader(f):
                if row and row[0].strip():
                    phone = row[0].strip().replace('+', '').replace(' ', '')
                    phones.append(phone)
    except FileNotFoundError:
        print(f"Xato: {csv_path} fayli topilmadi!")
        return []
    return phones

async def main():
    if not os.path.exists(SESSIONS_DIR):
        os.makedirs(SESSIONS_DIR)

    api_key = load_xevil_key()
    if not api_key:
        print("XEvil API kaliti topilmadi! xevilkey.csv faylini tekshiring.")
        return

    success_set = load_success_for_current_giv()
    print(f"Hozirgi GIV bo'yicha allaqachon success: {len(success_set)} ta")
    print(f"GIV ID: {TARGET_REF_ID}")
    print(f"Captcha max retry: {MAX_CAPTCHA_RETRIES}")

    phlist = read_phones(PHONE_CSV)
    if not phlist:
        print('Telefon raqamlari topilmadi. phone.csv faylini tekshiring.')
        return

    remaining = [p for p in phlist if p not in success_set]
    print(f"Jami akkauntlar: {len(phlist)}")
    print(f"Qolgan (ishlatiladigan): {len(remaining)}")
    print(f"Maqsadli bot: @{TARGET_BOT}")
    print(f"Tez rejim ishga tushmoqda (Parallel: {CONCURRENCY})...\n")

    if not remaining:
        print("Barcha akkauntlar allaqachon SHU GIV da success. Hech narsa qilinmaydi.")
        return

    await handle_tez(remaining, api_key, success_set)
    print("\nBarcha amallar yakunlandi.")

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nDastur to'xtatildi.")