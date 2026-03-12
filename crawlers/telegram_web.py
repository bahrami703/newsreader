import requests
import sys
import re
import time
from bs4 import BeautifulSoup
from crawlers.base import normalize_item
from utils import parse_date
from config import TELEGRAM_CHANNELS, REQUEST_TIMEOUT, RETRY_DELAY, MAX_PAGES

def fetch_channel(channel_handle, display_name, start_dt, end_dt, mode, session):
    collected = []
    url = f"https://t.me/s/{channel_handle}"
    pages_fetched = 0
    stop = False

    while not stop and pages_fetched < MAX_PAGES:
        pages_fetched += 1
        print(f"[Telegram] {display_name}: fetching page {pages_fetched}...")

        try:
            response = session.get(url, timeout=REQUEST_TIMEOUT)

            if response.status_code == 429:
                time.sleep(RETRY_DELAY * 2)
                response = session.get(url, timeout=REQUEST_TIMEOUT)

            if response.status_code != 200:
                print(f"[WARN {display_name}]: HTTP {response.status_code}", file=sys.stderr)
                break

            response.raise_for_status()

        except requests.RequestException as e:
            print(f"[WARN {display_name}]: {e}", file=sys.stderr)
            break

        soup = BeautifulSoup(response.text, "html.parser")
        wraps = soup.find_all("div", class_="tgme_widget_message_wrap")

        if not wraps:
            break

        page_items = []

        for wrap in wraps:
            msg_div = wrap.find("div", class_="tgme_widget_message")
            if not msg_div:
                continue

            data_post = msg_div.get("data-post", "")
            try:
                message_id = int(data_post.split("/")[-1])
            except ValueError:
                continue

            time_tag = wrap.find("time")
            if not time_tag:
                continue

            try:
                timestamp = parse_date(time_tag.get("datetime", ""))
            except (ValueError, KeyError):
                continue

            text_div = wrap.find("div", class_="tgme_widget_message_text")
            content_text = text_div.get_text(separator="\n").strip() if text_div else ""
            if not content_text:
                continue

            image_url = None
            if mode == "text-image":
                photo = wrap.find("a", class_="tgme_widget_message_photo_wrap")
                if photo:
                    style = photo.get("style", "")
                    match = re.search(r"background-image:url\('(.+?)'\)", style)
                    if match:
                        image_url = match.group(1)

            page_items.append((message_id, timestamp, content_text, image_url))

        if not page_items:
            break

        oldest_id = min(mid for mid, *_ in page_items)
        oldest_ts = min(ts for _, ts, *_ in page_items)

        for message_id, timestamp, content_text, image_url in page_items:
            if start_dt <= timestamp <= end_dt:
                collected.append(
                    normalize_item(display_name, timestamp, "", content_text, image_url, mode)
                )

        if oldest_ts < start_dt:
            stop = True
        else:
            url = f"https://t.me/s/{channel_handle}?before={oldest_id}"

        time.sleep(0.5)

    print(f"[Telegram] {display_name}: collected {len(collected)} items across {pages_fetched} pages")
    return collected

def fetch_all(start_dt, end_dt, mode):
    session = requests.Session()
    results = []

    for display_name, channel_handle in TELEGRAM_CHANNELS.items():
        channel_results = fetch_channel(channel_handle, display_name, start_dt, end_dt, mode, session)
        results.extend(channel_results)

    return results
