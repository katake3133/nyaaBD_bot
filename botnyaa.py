import re, json, os, sys, time, requests
import xml.etree.ElementTree as ET

TOKEN   = os.environ["BOT_TOKEN"].strip()
CHAT_ID = os.environ["CHAT_ID"].strip()

# كل الأقسام، أول 3 صفحات
RSS_URLS = [f"https://nyaa.si/?page=rss&c=0_0&f=0&p={p}" for p in (1, 2, 3)]

# أي bd (ripbd, mvbd, remuxbd, BDRip, BDMV...) أو بلوراي بأي صيغة
PATTERN = re.compile(r"bd|blu[\s._-]?ray|br[\s._-]?rip|remux", re.I)

SEEN_FILE = "seen.json"
NS = {"nyaa": "https://nyaa.si/xmlns/nyaa"}
MAX_SEEN = 5000
HEADERS = {"User-Agent": "Mozilla/5.0"}


def send(text):
    for _ in range(4):
        r = requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            data={"chat_id": CHAT_ID, "text": text,
                  "disable_web_page_preview": "true"},
            timeout=30,
        )
        if r.status_code == 429:
            try:
                wait = r.json()["parameters"]["retry_after"]
            except Exception:
                wait = 5
            time.sleep(wait + 1)
            continue
        r.raise_for_status()
        return
    raise RuntimeError("Telegram rate limit")


def chunks(entries, limit=3800):
    cur, ids, size = [], [], 0
    for guid, text in entries:
        if cur and size + len(text) + 2 > limit:
            yield ids, "\n\n".join(cur)
            cur, ids, size = [], [], 0
        cur.append(text)
        ids.append(guid)
        size += len(text) + 2
    if cur:
        yield ids, "\n\n".join(cur)


# ---- تحميل القائمة المحفوظة ----
first_run = True
seen_list = []
if os.path.exists(SEEN_FILE):
    try:
        seen_list = json.load(open(SEEN_FILE))
        first_run = False
    except Exception:
        seen_list = []
seen = set(seen_list)

# ---- جلب الإصدارات ----
items = []
for url in RSS_URLS:
    try:
        r = requests.get(url, timeout=30, headers=HEADERS)
        r.raise_for_status()
        items += list(ET.fromstring(r.content).iter("item"))
    except Exception as e:
        print("skip page:", url, e)
    time.sleep(1)

if not items:
    print("no items fetched, will retry next run")
    sys.exit(0)

# ---- فرز الجديد ----
seen_before = set(seen)
known = sum(1 for it in items if (it.findtext("guid", "") or "") in seen_before)
matches = []
for item in items:
    title = item.findtext("title", "") or ""
    guid  = item.findtext("guid", "") or ""
    size  = item.findtext("nyaa:size", "", NS)
    seeds = item.findtext("nyaa:seeders", "", NS)
    if not guid or guid in seen:
        continue
    if first_run or not PATTERN.search(title):
        seen.add(guid)
        seen_list.append(guid)
    else:
        text = f"📀 {title}\n📦 {size} | 🌱 {seeds}\n{guid}"
        matches.append((guid, text[:600]))

# كاشف الفجوات: إذا كل الإصدارات المجلوبة جديدة فقد فاتتنا إصدارات
if not first_run and known == 0:
    matches.insert(0, ("gap", "⚠️ تنبيه: قد تكون فاتتك إصدارات بين الفحصين (الموقع مزدحم). زد عدد الصفحات في RSS_URLS."))

try:
    if first_run:
        send("✅ البوت يعمل. سأرسل لك الجديد فقط من الآن.")
    else:
        for ids, msg in chunks(matches):
            send(msg)
            for g in ids:               # نسجّل فقط ما أُرسل فعلاً
                seen.add(g)
                seen_list.append(g)
            time.sleep(1)
finally:
    if not first_run or seen_list:
        json.dump(seen_list[-MAX_SEEN:], open(SEEN_FILE, "w"))
