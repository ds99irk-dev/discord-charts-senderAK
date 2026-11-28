import os
import random
import time
from pathlib import Path
import requests

TOKEN = os.environ.get("DISCORD_TOKEN", "").strip()
CHANNEL_ID = os.environ.get("CHANNEL_ID", "").strip()
IMAGES_DIR = Path("images")
VALID_EXTS = {".png", ".jpg", ".jpeg", ".webp"}

# 2-min slowmode se safe gap: ~2.33 min (140s) se ~2.83 min (170s)
MIN_GAP_SEC = 140
MAX_GAP_SEC = 170
MAX_PER_RUN = 5


def post_image_with_retry(image_path: Path, max_retries: int = 2) -> None:
    url = f"https://discord.com/api/v9/channels/{CHANNEL_ID}/messages"
    headers = {"Authorization": TOKEN}

    for attempt in range(max_retries + 1):
        with image_path.open("rb") as f:
            resp = requests.post(
                url,
                headers=headers,
                files={"file": (image_path.name, f)},
                timeout=30,
            )

        if resp.status_code in (200, 201):
            print(f"[SUCCESS] Sent: {image_path.name}")
            return

        if resp.status_code == 429 and attempt < max_retries:
            try:
                retry_after = float(resp.json().get("retry_after", 15))
            except Exception:
                retry_after = 15.0
            sleep_for = max(5.0, retry_after + 3.0)
            print(f"[429 WAIT] {sleep_for:.1f}s wait karke retry...")
            time.sleep(sleep_for)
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
    if not images:
        raise RuntimeError("images/ folder mein koi valid image nahi mili.")

    count = min(MAX_PER_RUN, len(images))
    selected = random.sample(images, k=count)
    print(f"[INFO] Is run mein {count} images bheji jayengi.")

    for idx, img_path in enumerate(selected):
        post_image_with_retry(img_path)

        if idx < len(selected) - 1:
            gap_sec = random.randint(MIN_GAP_SEC, MAX_GAP_SEC)
            print(f"[WAIT] {round(gap_sec / 60, 2)} min ({gap_sec}s) baad agla chart...")
            time.sleep(gap_sec)


if __name__ == "__main__":
    main()
