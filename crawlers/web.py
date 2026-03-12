import feedparser
import requests
import sys
from bs4 import BeautifulSoup
from crawlers.base import normalize_item
from config import RSS_FEEDS, GOOGLE_NEWS_SOURCES, REQUEST_TIMEOUT

def clean_html(text):
    if not text:
        return ""
    soup = BeautifulSoup(text, 'html.parser')
    return soup.get_text(separator=' ', strip=True)

def fetch_rss(start_dt, end_dt, mode):
    results = []
    
    for source_name, feed_url in RSS_FEEDS.items():
        try:
            resp = requests.get(feed_url, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            feed = feedparser.parse(resp.content)
            
            for entry in feed.entries:
                title = entry.get('title', '')
                summary = entry.get('summary', '')
                
                if 'published_parsed' in entry:
                    from datetime import datetime
                    from zoneinfo import ZoneInfo
                    pub_time = datetime(*entry.published_parsed[:6], tzinfo=ZoneInfo('UTC'))
                else:
                    continue
                
                if not (start_dt <= pub_time <= end_dt):
                    continue
                
                summary = clean_html(summary)
                
                image_url = None
                if mode == "text-image":
                    if 'enclosures' in entry and entry.enclosures:
                        for enc in entry.enclosures:
                            if enc.get('type', '').startswith('image/'):
                                image_url = enc.get('href')
                                break
                
                item = normalize_item(source_name, pub_time, title, summary, image_url, mode)
                results.append(item)
        
        except requests.RequestException as e:
            print(f"[WARN {source_name}]: {e}", file=sys.stderr)
            continue
    
    return results
