import mimetypes
import os
import random
import time
from pathlib import Path
import requests

TOKEN = os.environ.get("DISCORD_TOKEN", "").strip()
CHANNEL_ID = os.environ.get("CHANNEL_ID", "").strip()
IMAGES_DIR = Path("images")

VALID_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".jfif"}

# 120s slowmode ke liye safe gap (~2.42 min se ~3.25 min)
MIN_GAP_SEC = 145
MAX_GAP_SEC = 195
MAX_PER_RUN = 3


def guess_mime(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".jfif":
        return "image/jpeg"
    mime, _ = mimetypes.guess_type(path.name)
    return mime or "application/octet-stream"


def post_image_safely(image_path: Path, max_retries: int = 5) -> None:
    url = f"https://discord.com/api/v9/channels/{CHANNEL_ID}/messages"
    headers = {"Authorization": TOKEN}
    safe_name = image_path.name.replace(" ", "_")
    mime_type = guess_mime(image_path)

    for attempt in range(max_retries + 1):
        with image_path.open("rb") as f:
            resp = requests.post(
                url,
                headers=headers,
                files={"file": (safe_name, f, mime_type)},
                timeout=30,
            )

        if resp.status_code in (200, 201):
            print(f"[SUCCESS] Sent: {image_path.name}", flush=True)
            return

        if resp.status_code == 429 and attempt < max_retries:
            try:
                retry_after = float(resp.json().get("retry_after", 125))
            except Exception:
                retry_after = 125.0
            wait_sec = max(10.0, retry_after + 10.0)
            print(
                f"[429/SLOWMODE #{attempt + 1}] {wait_sec:.1f}s wait karke retry ({image_path.name})...",
                flush=True,
            )
            time.sleep(wait_sec)
            continue

        raise RuntimeError(f"[HTTP {resp.status_code}] Failed ({image_path.name}): {resp.text}")


def main():
    if not TOKEN or not CHANNEL_ID:
        raise RuntimeError("DISCORD_TOKEN ya CHANNEL_ID missing hai.")

    if not IMAGES_DIR.exists():
        raise RuntimeError("images/ folder nahi mila.")

    images = sorted(
        [p for p in IMAGES_DIR.iterdir() if p.is_file() and p.suffix.lower() in VALID_EXTS]
    )
    print(f"[INFO] Total valid images found: {len(images)}", flush=True)
    if not images:
        raise RuntimeError("images/ folder mein koi valid image nahi mili.")

    start_wait = random.randint(15, 40)
    print(f"[START WAIT] {start_wait}s baad pehla chart...", flush=True)
    time.sleep(start_wait)

    count = min(MAX_PER_RUN, len(images))
    selected = random.sample(images, k=count)

    for idx, img_path in enumerate(selected):
        post_image_safely(img_path)

        if idx < len(selected) - 1:
            gap_sec = random.randint(MIN_GAP_SEC, MAX_GAP_SEC)
            print(
                f"[WAIT] {round(gap_sec / 60, 2)} min ({gap_sec}s) baad agla chart...",
                flush=True,
            )
            time.sleep(gap_sec)


if __name__ == "__main__":
    main()
