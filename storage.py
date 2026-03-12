import json
import hashlib
from pathlib import Path
import requests
import sys
from config import DATA_FILE, OUTPUT_DIR, REQUEST_TIMEOUT

def save(items):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    existing = load()
    existing_map = {item['id']: item for item in existing}
    
    for item in items:
        existing_map[item['id']] = item
    
    with open(DATA_FILE, 'w') as f:
        json.dump(list(existing_map.values()), f, indent=2)

def load():
    if not DATA_FILE.exists():
        return []
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def download_image(url, images_dir):
    try:
        images_dir.mkdir(parents=True, exist_ok=True)
        resp = requests.get(url, timeout=REQUEST_TIMEOUT, allow_redirects=True)
        resp.raise_for_status()
        
        ext = Path(url).suffix or '.jpg'
        if not ext.startswith('.'):
            ext = '.' + ext
        
        filename = hashlib.sha1(url.encode()).hexdigest() + ext
        filepath = images_dir / filename
        
        with open(filepath, 'wb') as f:
            f.write(resp.content)
        
        return filepath
    except requests.RequestException as e:
        print(f"[WARN] Failed to download image: {e}", file=sys.stderr)
        return None
