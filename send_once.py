import os
import random
import time
import requests

IMAGE_FOLDER = "images"
REQUEST_TIMEOUT = 25
VALID_EXTS = (".png", ".jpg", ".jpeg", ".webp")


def get_images(folder: str) -> list[str]:
    if not os.path.exists(folder):
        os.makedirs(folder, exist_ok=True)
        return []
    files = []
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if os.path.isfile(path) and name.lower().endswith(VALID_EXTS):
            files.append(path)
    return files


def send_image(token: str, channel_id: str, image_path: str) -> bool:
    url = f"https://discord.com/api/v9/channels/{channel_id}/messages"
    headers = {
        "Authorization": token,
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
    }

    filename = os.path.basename(image_path)
    try:
        with open(image_path, "rb") as f:
            files = {"files[0]": (filename, f, "application/octet-stream")}
            resp = requests.post(url, headers=headers, files=files, timeout=REQUEST_TIMEOUT)
    except requests.RequestException as exc:
        print(f"[NET ERROR] {exc}")
        return False

    if resp.status_code in (200, 201):
        print(f"[SUCCESS] Sent: {filename}")
        return True

    print(f"[HTTP {resp.status_code}] Failed ({filename}): {resp.text[:200]}")
    return False


def main() -> None:
    token = os.getenv("DISCORD_TOKEN", "").strip()
    channel_id = os.getenv("CHANNEL_ID", "").strip()

    if not token or not channel_id:
        print("[ERROR] DISCORD_TOKEN ya CHANNEL_ID secret set nahi hai.")
        raise SystemExit(1)

    images = get_images(IMAGE_FOLDER)
    if not images:
        print(f"[INFO] '{IMAGE_FOLDER}' mein koi image nahi mili.")
        return

    # Natural timing ke liye chhota random jitter
    jitter = random.randint(10, 35)
    print(f"[WAIT] {jitter}s baad ek image bheji jayegi...")
    time.sleep(jitter)

    chosen = random.choice(images)
    if not send_image(token, channel_id, chosen):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
