import os
import random
import time
from pathlib import Path
import requests

TOKEN = os.environ.get("DISCORD_TOKEN", "").strip()
CHANNEL_ID = os.environ.get("CHANNEL_ID", "").strip()
IMAGES_DIR = Path("images")
STATE_FILE = Path(".last_sent.txt")
VALID_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def main():
    if not TOKEN or not CHANNEL_ID:
        raise RuntimeError("DISCORD_TOKEN ya CHANNEL_ID missing hai.")

    images = sorted(
        [p for p in IMAGES_DIR.iterdir() if p.is_file() and p.suffix.lower() in VALID_EXTS]
    )
    if not images:
        raise RuntimeError("images/ folder mein koi image nahi mili.")

    last_sent = STATE_FILE.read_text(encoding="utf-8").strip() if STATE_FILE.exists() else ""
    options = [p for p in images if p.name != last_sent] or images
    chosen = random.choice(options)

    # 2.0 se 3.0 minute ke beech variable wait (jaise 2.2m, 2.5m, 2.3m)
    wait_sec = round(random.uniform(120, 180), 1)
    print(f"[WAIT] {round(wait_sec / 60, 2)} min ({wait_sec}s) baad {chosen.name} bheji jayegi...")
    time.sleep(wait_sec)

    url = f"https://discord.com/api/v9/channels/{CHANNEL_ID}/messages"
    headers = {"Authorization": TOKEN}

    with chosen.open("rb") as f:
        resp = requests.post(url, headers=headers, files={"file": (chosen.name, f)}, timeout=30)

    if resp.status_code in (200, 201):
        STATE_FILE.write_text(chosen.name, encoding="utf-8")
        print(f"[SUCCESS] Sent: {chosen.name}")
    elif resp.status_code == 429:
        retry_after = resp.json().get("retry_after", 15)
        raise RuntimeError(f"[RATE LIMIT 429] {retry_after}s baad try karein.")
    else:
        raise RuntimeError(f"[HTTP {resp.status_code}] {resp.text}")


if __name__ == "__main__":
    main()
