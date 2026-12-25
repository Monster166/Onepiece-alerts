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

def get_latest_shadowss():
    try:
        r = requests.get("https://shadowss.net/manga/one-piece/", headers=headers, timeout=20)
        if r.status_code == 200:
            # نستخرجو أرقام الفصول من كود الصفحة
            matches = re.findall(r'"slug":"chapter-(\d+)"', r.text)
            if matches:
                nums = [int(x) for x in matches]
                return max(nums)
    except Exception as e:
        print("Shadowss error:", e)
    return None

latest = get_latest_shadowss()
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
        chapter_url = f"https://shadowss.net/manga/one-piece/chapter-{latest}"
        requests.post(
            f"https://ntfy.sh/{TOPIC}",
            data=f"نزل الفصل الجديد {latest} من ون بيس! افتح واقرأه دابا 🔥\n{chapter_url}".encode("utf-8"),
            headers={
                "Title": f"One Piece Chapter {latest} Released!",
                "Priority": "5",
                "Tags": "rotating_light",
                "Click": chapter_url
            },
            timeout=15
        )
        print("Notification sent!")
else:
    print("No new chapter.")
