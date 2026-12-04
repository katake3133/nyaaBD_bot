import re, json, os, requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, unquote

TOKEN    = os.environ["BOT_TOKEN"]
CHAT_ID  = os.environ["CHAT_ID"]
SITE_URL = os.environ["SITE_URL"]

PATTERN   = re.compile(r"bd|blu[\s._-]?ray", re.I)
SEEN_FILE = "seen.json"

seen = set(json.load(open(SEEN_FILE))) if os.path.exists(SEEN_FILE) else set()

def get_links():
    html = requests.get(SITE_URL, timeout=30).text
    soup = BeautifulSoup(html, "html.parser")
    for a in soup.find_all("a", href=True):
        url = urljoin(SITE_URL, a["href"])
        name = unquote(url.rstrip("/").split("/")[-1])
        yield name, url

def send(text):
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                  data={"chat_id": CHAT_ID, "text": text}, timeout=30)

new = []
for name, url in get_links():
    if url not in seen and PATTERN.search(name):
        new.append((name, url))
        seen.add(url)

# أرسل كل الجديد برسائل مجمّعة (حتى 10 روابط في الرسالة)
for i in range(0, len(new), 10):
    chunk = new[i:i+10]
    send("\n\n".join(f"📀 {n}\n{u}" for n, u in chunk))

json.dump(sorted(seen), open(SEEN_FILE, "w"), ensure_ascii=False)
