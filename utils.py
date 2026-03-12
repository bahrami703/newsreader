import hashlib
import re
from datetime import datetime
from zoneinfo import ZoneInfo
from dateutil.parser import isoparse
from langdetect import detect, DetectorFactory
from config import EMOJI_MODE
import emoji

DetectorFactory.seed = 0

def parse_date(s):
    dt = isoparse(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=ZoneInfo("UTC"))
    return dt.astimezone(ZoneInfo("UTC"))

def generate_id(source, timestamp, text):
    content = f"{source}{timestamp}{text[:80]}"
    return hashlib.sha1(content.encode()).hexdigest()

def detect_language(text):
    try:
        return detect(text)
    except Exception:
        return "en"

def escape_latex(text):
    chars = [('\\', r'\textbackslash{}'), ('&', r'\&'), ('%', r'\%'), 
             ('$', r'\$'), ('#', r'\#'), ('_', r'\_'), ('{', r'\{'), 
             ('}', r'\}'), ('~', r'\textasciitilde{}'), ('^', r'\textasciicircum{}')]
    result = text
    for char, escaped in chars:
        result = result.replace(char, escaped)
    return result

def escape_latex_rtl(text):
    result = []
    i = 0
    while i < len(text):
        if text[i:i+5] == r'\LRE{':
            j = i + 5
            depth = 1
            while j < len(text) and depth > 0:
                if text[j] == '{':
                    depth += 1
                elif text[j] == '}':
                    depth -= 1
                j += 1
            result.append(text[i:j])
            i = j
        else:
            ch = text[i]
            if ch == '\\':
                result.append(r'\textbackslash{}')
            elif ch == '{':
                result.append(r'\{')
            elif ch == '}':
                result.append(r'\}')
            else:
                result.append(ch)
            i += 1
    return ''.join(result)

def strip_emojis(text):
    if EMOJI_MODE == "describe":
        return emoji.demojize(text, delimiters=(' [', '] '))
    return emoji.replace_emoji(text, replace='')

def tag_ltr_in_rtl(text):
    patterns = [
        r'https?://[^\s\u0600-\u06FF]+',
        r't\.me/[^\s\u0600-\u06FF]+',
        r'@[A-Za-z0-9_]+',
        r'#[A-Za-z0-9_]+',
        r'[A-Za-z][A-Za-z0-9\-_\.]{1,}',
        r'\d[\d,.:٪\-/]*',
    ]
    
    combined_pattern = '|'.join(f'({p})' for p in patterns)
    
    def replace_func(match):
        text = match.group(0)
        return r'\LRE{' + text + '}'
    
    result = re.sub(combined_pattern, replace_func, text)
    
    return result

def render_item_text(text, is_rtl):
    text = strip_emojis(text)
    if is_rtl:
        text = tag_ltr_in_rtl(text)
        text = escape_latex_rtl(text)
    else:
        text = escape_latex(text)
    return text

def print_stats(items):
    from collections import Counter
    sources = [item['source'] for item in items]
    counts = Counter(sources)
    
    print("=" * 40)
    print(" CRAWL STATISTICS")
    print("=" * 40)
    print(" Source                  | Count")
    print("-" * 40)
    
    for source in sorted(counts.keys()):
        print(f" {source:<23}| {counts[source]}")
    
    print("-" * 40)
    print(f" {'TOTAL':<23}| {len(items)}")
    print("=" * 40)
    
    en_count = sum(1 for item in items if item['language'] == 'en')
    fa_count = sum(1 for item in items if item['language'] == 'fa')
    print(f" Language: EN: {en_count} | FA: {fa_count}")
    print("=" * 40)
