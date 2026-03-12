import asyncio
import sys
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from crawlers.base import normalize_item
from config import SESSION_FILE, TELEGRAM_API_ID, TELEGRAM_API_HASH, TELEGRAM_PHONE, TELEGRAM_PAGINATION_LIMIT
from config import TELEGRAM_CHANNELS

async def fetch_all_async(start_dt, end_dt, mode):
    if not TELEGRAM_API_ID or not TELEGRAM_API_HASH:
        return []
    
    client = TelegramClient(str(SESSION_FILE), TELEGRAM_API_ID, TELEGRAM_API_HASH)
    results = []
    
    try:
        await client.start(phone=TELEGRAM_PHONE)
    except SessionPasswordNeededError:
        print("[WARN] Telegram 2FA required, skipping API mode", file=sys.stderr)
        return []
    except Exception as e:
        print(f"[WARN] Telegram auth failed: {e}. Check .env TELEGRAM_API_ID/HASH", file=sys.stderr)
        return []
    
    try:
        for display_name, channel_handle in TELEGRAM_CHANNELS.items():
            try:
                async for message in client.iter_messages(channel_handle, reverse=False, limit=TELEGRAM_PAGINATION_LIMIT):
                    if not message.text:
                        continue
                    
                    timestamp = message.date
                    if timestamp.tzinfo is None:
                        from zoneinfo import ZoneInfo
                        timestamp = timestamp.replace(tzinfo=ZoneInfo('UTC'))
                    
                    if not (start_dt <= timestamp <= end_dt):
                        continue
                    
                    image_url = None
                    image_local_path = None
                    if mode == "text-image" and message.photo:
                        try:
                            from config import IMAGES_DIR
                            from storage import download_image
                            import hashlib
                            from pathlib import Path
                            
                            photo_path = await client.download_media(message.photo)
                            if photo_path:
                                image_local_path = str(Path(photo_path))
                        except Exception as e:
                            pass
                    
                    item = normalize_item(display_name, timestamp, "", message.text, image_url, mode)
                    if image_local_path:
                        item['image_local_path'] = image_local_path
                    results.append(item)
            
            except Exception as e:
                print(f"[WARN {display_name}]: {e}", file=sys.stderr)
                continue
    
    finally:
        await client.disconnect()
    
    return results

def fetch_all(start_dt, end_dt, mode):
    return asyncio.run(fetch_all_async(start_dt, end_dt, mode))
