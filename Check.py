import os
import re
import sys
import requests
from pathlib import Path

TOPIC = os.environ.get("NTFY_TOPIC", "")
FILE = Path("last_chapter.txt")

headers = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    "Accept-Language": "ar,en-US;q=0.9,en;q=0.8"
}

def send_ntfy(msg, title="One Piece Alert", priority="5"):
    if not TOPIC:
        print("ERROR: NTFY_TOPIC secret is missing!")
        return
    try:
        r = requests.post(
            f"https://ntfy.sh/{TOPIC}",
            data=msg.encode("utf-8"),
            headers={
                "Title": title,
                "Priority": priority,
                "Tags": "rotating_light",
                "Click": "https://shadowss.net/"
            },
            timeout=15
        )
        print("ntfy response:", r.status_code)
    except Exception as e:
        print("ntfy error:", e)

def get_latest_chapter():
    urls = [
        "https://shadowss.net/series/one-piece/",
        "https://shadowss.net/manga/one-piece/",
        "https://shadowss.net/one-piece/",
        "https://shadowss.net/"
    ]
    for url in urls:
        try:
            r = requests.get(url, headers=headers, timeout=20)
            print("Testing URL:", url, "| Status:", r.status_code, "| Size:", len(r.text))
            if r.status_code == 200:
                patterns = [
                    r'chapter[-_]?(\d{3,4})',
                    r'one-piece[-_]?(?:chapter[-_]?)?(\d{3,4})',
                    r'الفصل\s*(\d{3,4})',
                ]
                found = []
                for p in patterns:
                    m = re.findall(p, r.text, re.IGNORECASE)
                    for x in m:
                        n = int(x)
                        if 1000 <= n <= 2000:
                            found.append(n)
                if found:
                    latest = max(found)
                    print("Latest chapter found:", latest)
                    return latest
        except Exception as e:
            print("Fetch error:", url, e)
    return None

latest = get_latest_chapter()

if latest is None:
    print("Could not find chapter number on shadowss.net")
    send_ntfy("تجربة: السكريبت اشتغل، لكن ما قدرش يلقى رقم الفصل من الموقع.", "Test Notification")
    sys.exit(0)

last = 0
if FILE.exists():
    try:
        last = int(FILE.read_text().strip())
    except:
        last = 0

print("Latest:", latest, "| Last saved:", last)

if last == 0:
    FILE.write_text(str(latest))
    send_ntfy(f"تم تفعيل المراقبة بنجاح! آخر فصل حالياً هو {latest}", f"One Piece Tracker Ready (Ch {latest})")
    sys.exit(0)

if latest > last:
    FILE.write_text(str(latest))
    msg = f"نزل الفصل الجديد {latest} من ون بيس! افتح واقرأه دابا 🔥\nhttps://shadowss.net/"
    send_ntfy(msg, f"One Piece Chapter {latest} Released!")
    print("Notification sent!")
else:
    print("No new chapter yet.")
