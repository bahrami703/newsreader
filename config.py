import os
from pathlib import Path
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

load_dotenv()

# --- Paths ---
BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "output"
IMAGES_DIR = OUTPUT_DIR / "images"
DATA_FILE = OUTPUT_DIR / "data.json"
SESSION_FILE = BASE_DIR / "session.session"

# --- Timezone ---
REPORT_TZ = ZoneInfo(os.getenv("REPORT_TZ", "Asia/Tehran"))

# --- Telegram Sources ---
TELEGRAM_CHANNELS = {
    "Wire Witness": "wfwitness",
    "Intel Slava": "rnintel",
    "Entekhab": "entekhab_ir",
    "BBC Persian": "bbcpersian",
    "Iran International": "IranintlTV",
    "VahidOnline": "VahidOnline",
    "DW Persian": "dw_farsi",
    "The Defender Dome": "DefenderDome",
    "Iran Monitor": "iranmonitor_org",
}

# --- RSS Sources ---
RSS_FEEDS = {
    "CNN": "https://news.google.com/rss/search?q=when:24h+site:cnn.com&hl=en-US&gl=US&ceid=US:en",
    "BBC": "http://feeds.bbci.co.uk/news/rss.xml",
    "Associated Press": "https://news.google.com/rss/search?q=when:24h+site:apnews.com&hl=en-US&gl=US&ceid=US:en",
    "FoxNews": "https://moxie.foxnews.com/google-publisher/latest.xml",
    "Iran International Site": "https://www.iranintl.com/feed",
    "Axios": "https://news.google.com/rss/search?q=when:24h+site:apnews.com+world&hl=en-US&gl=US&ceid=US:en",
}

GOOGLE_NEWS_SOURCES = {"CNN", "Associated Press", "Axios"}

# --- Telegram Settings ---
TELEGRAM_MODE = os.getenv("TELEGRAM_MODE", "web")
TELEGRAM_API_ID = int(os.getenv("TELEGRAM_API_ID", "0"))
TELEGRAM_API_HASH = os.getenv("TELEGRAM_API_HASH", "")
TELEGRAM_PHONE = os.getenv("TELEGRAM_PHONE", "")
REQUEST_TIMEOUT = 120
RETRY_DELAY = 2
TELEGRAM_PAGINATION_LIMIT = 200
MAX_PAGES = 200

# --- LaTeX Settings ---
PDF_PASSES = 2
IMAGE_MAX_HEIGHT = 0.4

# --- Content Settings ---
EMOJI_MODE = "strip"
