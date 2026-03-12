from collections import OrderedDict
import itertools
from datetime import datetime
from zoneinfo import ZoneInfo
from jinja2 import Environment, FileSystemLoader
from pathlib import Path
from config import OUTPUT_DIR, REPORT_TZ, TELEGRAM_CHANNELS, RSS_FEEDS
from utils import render_item_text

def build_hourly_groups(items):
    sorted_items = sorted(items, key=lambda x: x['timestamp'])
    groups = OrderedDict()
    
    for hour_key, hour_items in itertools.groupby(sorted_items, key=lambda x: x['timestamp'][:13]):
        items_list = list(hour_items)
        hour_label = f"{hour_key[11:13]}:00 — {hour_key[11:13]}:59 UTC"
        groups[hour_label] = items_list
    
    return groups

def build_source_groups(items):
    all_sources = list(TELEGRAM_CHANNELS.keys()) + list(RSS_FEEDS.keys())
    all_sources = list(dict.fromkeys(all_sources))
    
    groups = OrderedDict()
    for source in sorted(all_sources):
        source_items = [item for item in items if item['source'] == source]
        groups[source] = source_items
    
    return groups

def build_stats(items):
    stats = []
    lang_breakdown = {'en': 0, 'fa': 0}
    
    sources_seen = set()
    for item in items:
        sources_seen.add(item['source'])
    
    source_data = {}
    for source in sources_seen:
        source_items = [item for item in items if item['source'] == source]
        en_count = sum(1 for item in source_items if item['language'] == 'en')
        fa_count = sum(1 for item in source_items if item['language'] == 'fa')
        
        source_data[source] = {
            'source': source,
            'count': len(source_items),
            'language_breakdown': {'en': en_count, 'fa': fa_count}
        }
        lang_breakdown['en'] += en_count
        lang_breakdown['fa'] += fa_count
    
    for source in sorted(source_data.keys()):
        stats.append(source_data[source])
    
    return stats, lang_breakdown

def prepare_item(item):
    augmented = item.copy()
    
    augmented['title_rendered'] = render_item_text(item['title'], item['rtl'])
    augmented['content_text_rendered'] = render_item_text(item['content_text'], item['rtl'])
    
    ts = datetime.fromisoformat(item['timestamp'])
    local_ts = ts.astimezone(REPORT_TZ)
    tz_abbr = local_ts.strftime('%Z')
    augmented['timestamp_display'] = local_ts.strftime(f'%d %b %Y %H:%M ({tz_abbr})')
    
    return augmented

def generate(items, start_dt, end_dt, out_stem, mode):
    prepared_items = [prepare_item(item) for item in items]
    
    hourly_groups = build_hourly_groups(prepared_items)
    source_groups = build_source_groups(prepared_items)
    stats, lang_breakdown = build_stats(prepared_items)
    
    sources_list = list(TELEGRAM_CHANNELS.keys()) + list(RSS_FEEDS.keys())
    
    env = Environment(loader=FileSystemLoader(str(Path(__file__).parent)))
    template = env.get_template('template.tex.j2')
    
    rendered = template.render(
        items=prepared_items,
        hourly_groups=hourly_groups,
        source_groups=source_groups,
        stats=stats,
        lang_breakdown=lang_breakdown,
        start_date=start_dt.strftime('%Y-%m-%d'),
        end_date=end_dt.strftime('%Y-%m-%d'),
        generated_at=datetime.now(ZoneInfo('UTC')).strftime('%Y-%m-%d %H:%M:%S UTC'),
        total_count=len(prepared_items),
        sources_list=sources_list,
    )
    
    tex_path = OUTPUT_DIR / f"{out_stem}.tex"
    with open(tex_path, 'w') as f:
        f.write(rendered)
    
    return tex_path
