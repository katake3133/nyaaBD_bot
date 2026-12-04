import re, json, os, requests
import xml.etree.ElementTree as ET

TOKEN   = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

# كل الأقسام. للأنمي فقط غيّرها إلى c=1_0
RSS_URL = "https://nyaa.si/?page=rss&c=0_0&f=0"

# أي كلمة فيها bd (ripbd, mvbd, remuxbd, BDRip, BDMV ...) أو بلوراي
PATTERN = re.compile(r"bd|blu[\s._-]?ray", re.I)

# استثناءات اختيارية للكلمات العادية التي فيها bd
EXCLUDE = re.compile(r"abd|bdsm", re.I)

SEEN_FILE = "seen.json"
NS = {"nyaa": "https://nyaa.si/xmlns/nyaa"}

first_run = not os.path.exists(SEEN_FILE)
seen = set(json.load(open(SEEN_FILE))) if not first_run else set()


def send(text):
    r = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": text, "disable_web_page_preview": "true"},
        timeout=30,
    )
    r.raise_for_status()


resp = requests.get(RSS_URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
resp.raise_for_status()
root = ET.fromstring(resp.content)

new = []
for item in root.iter("item"):
    title = item.findtext("title", "")
    guid  = item.findtext("guid", "")
    size  = item.findtext("nyaa:size", "", NS)
    seeds = item.findtext("nyaa:seeders", "", NS)

    if guid and guid not in seen:
        seen.add(guid)
        if PATTERN.search(title) and not EXCLUDE.search(title):
            new.append(f"📀 {title}\n📦 {size} | 🌱 {seeds}\n{guid}")

if first_run:
    send("✅ البوت يعمل. سأرسل لك الجديد فقط من الآن.")
else:
    for i in range(0, len(new), 8):
        send("\n\n".join(new[i:i + 8]))

json.dump(sorted(seen)[-2000:], open(SEEN_FILE, "w"))
