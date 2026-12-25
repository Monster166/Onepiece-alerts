import os
import re
import sys
import requests
from pathlib import Path

TOPIC = os.environ.get("NTFY_TOPIC", "")
FILE = Path("last_chapter.txt")

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def get_latest_tcb():
    try:
        r = requests.get("https://tcbonepiecechapters.com/mangas/5/one-piece", headers=headers, timeout=20)
        if r.status_code == 200:
            matches = re.findall(r"Chapter\s+(\d+(?:\.\d+)?)", r.text, re.IGNORECASE)
            if matches:
                nums = [float(x) for x in matches]
                return int(max(nums))
    except Exception as e:
        print("TCB error:", e)
    return None

def get_latest_reddit():
    try:
        r = requests.get("https://www.reddit.com/r/OnePiece/new.json?limit=25", headers=headers, timeout=20)
        if r.status_code == 200:
            posts = r.json().get("data", {}).get("children", [])
            for p in posts:
                title = p["data"].get("title", "")
                m = re.search(r"Chapter\s*(\d+)", title, re.IGNORECASE)
                if m and "chapter" in title.lower():
                    return int(m.group(1))
    except Exception as e:
        print("Reddit error:", e)
    return None

latest = get_latest_tcb() or get_latest_reddit()
if latest is None:
    print("Could not fetch latest chapter.")
    sys.exit(1)

print(f"Latest found: {latest}")

if FILE.exists():
    try:
        last = int(FILE.read_text().strip())
    except:
        last = 0
else:
    last = 0

if last == 0:
    FILE.write_text(str(latest))
    print(f"Initialized last_chapter to {latest}")
    sys.exit(0)

if latest > last:
    FILE.write_text(str(latest))
    if TOPIC:
        requests.post(
            f"https://ntfy.sh/{TOPIC}",
            data=f"نزل الفصل الجديد {latest} من ون بيس! افتح واقرأه دابا 🔥".encode("utf-8"),
            headers={
                "Title": f"One Piece Chapter {latest} Released!",
                "Priority": "5",
                "Tags": "rotating_light"
            },
            timeout=15
        )
        print("Notification sent!")
else:
    print("No new chapter.")
