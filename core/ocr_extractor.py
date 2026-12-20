import base64
import io
from pathlib import Path
from typing import Iterable

import cv2
import easyocr
import numpy as np
from PIL import Image, ImageOps

_reader: easyocr.Reader | None = None

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}

DIGITS = "0123456789"
LATIN = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
CYRILLIC = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдеёжзийклмнопрстуфхцчшщъыьэюя"

CHARSETS = {
    "digits": DIGITS,
    "latin": LATIN,
    "cyrillic": CYRILLIC,
    "letters": LATIN + CYRILLIC,
    "alnum": LATIN + DIGITS,
    "all": LATIN + CYRILLIC + DIGITS,
}


def get_reader(languages: list[str] | None = None, gpu: bool = False) -> easyocr.Reader:
    """EasyOCR Reader obyektini qaytaradi (bir marta yuklanadi)."""
    global _reader
    if _reader is None:
        _reader = easyocr.Reader(languages or ["ru", "en"], gpu=gpu)
    return _reader


def _prepare_rgb(image: Image.Image) -> np.ndarray:
    """Shaffof fonni oqqa aylantiradi, kichik rasmlarni kattalashtiradi va hoshiya qo'shadi."""
    if image.mode in ("P", "RGBA", "LA") or "transparency" in image.info:
        rgba = image.convert("RGBA")
        background = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        rgb = Image.alpha_composite(background, rgba).convert("RGB")
    else:
        rgb = image.convert("RGB")

    w, h = rgb.size
    if h < 80:
        scale = max(2, 100 // max(h, 1))
        rgb = rgb.resize((w * scale, h * scale), Image.Resampling.BICUBIC)
    padded = ImageOps.expand(rgb, border=20, fill=(255, 255, 255))
    return np.array(padded)


def _preprocess_color_bg(rgb: np.ndarray) -> np.ndarray:
    """Rangli fon va rangli matnlar uchun kontrast va binar tozalash."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    gray = clahe.apply(gray)
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Agar fon qora, matn oq bo'lib qolsa — inversiya qilamiz
    if np.mean(thresh) < 127:
        thresh = cv2.bitwise_not(thresh)

    kernel = np.ones((2, 2), np.uint8)
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
    return thresh


def _run_ocr(image_np: np.ndarray, mode: str = "all", min_conf: float = 0.25) -> tuple[str, float]:
    """EasyOCR orqali matn va o'rtacha ishonchlilik darajasini qaytaradi."""
    allowlist = CHARSETS.get(mode, CHARSETS["all"])
    reader = get_reader()

    results = reader.readtext(
        image_np,
        allowlist=allowlist,
        detail=1,
        paragraph=False,
        min_size=10,
        contrast_ths=0.3,
        adjust_contrast=0.5,
    )
    if not results:
        return "", 0.0

    filtered = [(bbox, text, conf) for bbox, text, conf in results if conf >= min_conf]
    if not filtered:
        return "", 0.0

    filtered.sort(key=lambda item: item[0][0][0])
    text = "".join(t for _, t, _ in filtered).replace(" ", "").strip()
    avg_conf = sum(c for _, _, c in filtered) / len(filtered)
    return text, avg_conf


def _extract_from_pil(image: Image.Image, mode: str = "all", uppercase: bool = False) -> str:
    """PIL Image obyektidan matn ajratib oladi (toza va rangli fonlar uchun)."""
    rgb = _prepare_rgb(image)
    text, conf = _run_ocr(rgb, mode=mode)

    if not text or conf < 0.60:
        cleaned = _preprocess_color_bg(rgb)
        alt_text, alt_conf = _run_ocr(cleaned, mode=mode)
        if alt_text and (not text or alt_conf > conf):
            text = alt_text

    return text.upper() if uppercase else text


def extract_text_from_image(
    image_path: str | Path,
    mode: str = "all",
    uppercase: bool = False,
) -> str:
    """Rasm faylidan matnni API-siz ajratib oladi."""
    with Image.open(image_path) as img:
        return _extract_from_pil(img, mode=mode, uppercase=uppercase)


def extract_text_from_bytes(
    image_bytes: bytes,
    mode: str = "all",
    uppercase: bool = False,
) -> str:
    """Raw bytes dan matnni API-siz ajratib oladi."""
    with Image.open(io.BytesIO(image_bytes)) as img:
        return _extract_from_pil(img, mode=mode, uppercase=uppercase)


def extract_text_from_base64(
    base64_string: str,
    mode: str = "all",
    uppercase: bool = False,
) -> str:
    """Base64 stringdan matnni API-siz ajratib oladi."""
    if "," in base64_string:
        base64_string = base64_string.split(",", 1)[1]
    image_bytes = base64.b64decode(base64_string)
    return extract_text_from_bytes(image_bytes, mode=mode, uppercase=uppercase)


def extract_many(
    image_paths: Iterable[str | Path],
    mode: str = "all",
    uppercase: bool = False,
) -> dict[str, str]:
    """Bir nechta rasmdan matn ajratib oladi."""
    return {
        str(path): extract_text_from_image(path, mode=mode, uppercase=uppercase)
        for path in image_paths
    }


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        target = Path(sys.argv[1])
        ocr_mode = sys.argv[2] if len(sys.argv) > 2 else "all"
        print(f"{target.name} -> {extract_text_from_image(target, mode=ocr_mode)}")
    else:
        folder = Path("caphoto")
        if not folder.exists():
            print("caphoto papkasi topilmadi.")
        else:
            images = sorted(
                p for p in folder.iterdir()
                if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
            )
            print(f"Jami rasmlar: {len(images)}")
            for img_path, text in extract_many(images[:10], mode="all").items():
                print(f"{Path(img_path).name} -> {text}")
