import click
import sys
from pathlib import Path
from utils import parse_date, print_stats
from config import OUTPUT_DIR, IMAGES_DIR, DATA_FILE, TELEGRAM_MODE
from storage import save, load
from crawlers.web import fetch_rss
from crawlers import telegram_web, telegram
from latex.generator import generate
from compiler import compile_pdf

@click.command()
@click.option('--start-date', required=True, help='Start date (YYYY-MM-DD or ISO8601)')
@click.option('--end-date', required=True, help='End date (YYYY-MM-DD or ISO8601)')
@click.option('--mode', default='text', type=click.Choice(['text', 'text-image']))
@click.option('--out', default='output', help='Output PDF stem')
@click.option('--skip-crawl', is_flag=True, help='Skip crawling, reuse data.json')
@click.option('--skip-compile', is_flag=True, help='Generate .tex only')
def main(start_date, end_date, mode, out, skip_crawl, skip_compile):
    start_dt = parse_date(start_date)
    end_dt = parse_date(end_date)
    
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    
    if not skip_crawl:
        if DATA_FILE.exists():
            DATA_FILE.unlink()
        
        rss_items = fetch_rss(start_dt, end_dt, mode)
        save(rss_items)
        
        if TELEGRAM_MODE == 'web':
            tg_items = telegram_web.fetch_all(start_dt, end_dt, mode)
        else:
            tg_items = telegram.fetch_all(start_dt, end_dt, mode)
        
        save(tg_items)
    
    items = load()
    
    print_stats(items)
    
    tex_path = generate(items, start_dt, end_dt, out, mode)
    print(f"Generated: {tex_path}")
    
    if not skip_compile:
        try:
            pdf_path = compile_pdf(tex_path)
            print(f"PDF: {pdf_path}")
        except FileNotFoundError:
            print("[ERROR] lualatex not found — install TeX Live", file=sys.stderr)
            sys.exit(1)
        except RuntimeError as e:
            print(f"[ERROR] {e}", file=sys.stderr)
            sys.exit(1)

if __name__ == '__main__':
    main()
