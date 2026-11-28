import os
import random
import time
from pathlib import Path
import requests

TOKEN = os.environ.get("DISCORD_TOKEN", "").strip()
CHANNEL_ID = os.environ.get("CHANNEL_ID", "").strip()
IMAGES_DIR = Path("images")
VALID_EXTS = {".png", ".jpg", ".jpeg", ".webp"}

# 2.15 min (129s) se 2.5 min (150s) — 2-min slowmode se hamesha upar
MIN_GAP_SEC = 129
MAX_GAP_SEC = 150
MAX_PER_RUN = 5  # 5 charts per run (~9-12 min total run time)


def send_image(image_path: Path) -> None:
    url = f"https://discord.com/api/v9/channels/{CHANNEL_ID}/messages"
    headers = {"Authorization": TOKEN}

    with image_path.open("rb") as f:
        resp = requests.post(
            url,
            headers=headers,
            files={"file": (image_path.name, f)},
            timeout=30,
        )

    if resp.status_code in (200, 201):
        print(f"[SUCCESS] Sent: {image_path.name}")
    elif resp.status_code == 429:
        retry_after = float(resp.json().get("retry_after", 20))
        raise RuntimeError(f"[RATE LIMIT 429] {retry_after}s wait karna hoga.")
    else:
        raise RuntimeError(f"[HTTP {resp.status_code}] {resp.text}")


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
    selected_images = random.sample(images, k=count)

    for idx, img_path in enumerate(selected_images):
        send_image(img_path)

        if idx < len(selected_images) - 1:
            gap_sec = random.randint(MIN_GAP_SEC, MAX_GAP_SEC)
            gap_min = round(gap_sec / 60, 2)
            print(f"[WAIT] {gap_min} min ({gap_sec}s) baad agla chart...")
            time.sleep(gap_sec)


if __name__ == "__main__":
    main()
