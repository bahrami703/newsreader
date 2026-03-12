from utils import generate_id, detect_language
from storage import download_image
from config import IMAGES_DIR

def normalize_item(source, timestamp, title, content_text, image_url, mode):
    lang = detect_language(content_text or "")
    image_local_path = None
    
    if mode == "text-image" and image_url:
        image_local_path = download_image(image_url, IMAGES_DIR)
    
    return {
        "id": generate_id(source, timestamp, content_text or ""),
        "source": source,
        "timestamp": timestamp.isoformat(),
        "title": title or "",
        "content_text": content_text or "",
        "image_url": image_url,
        "image_local_path": str(image_local_path) if image_local_path else None,
        "language": lang,
        "rtl": lang == "fa",
    }
