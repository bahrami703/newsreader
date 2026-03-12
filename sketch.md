# Sketch

## Module Map
| Module | Purpose |
|---|---|
| main.py | CLI entry, orchestration |
| config.py | All constants, paths, source lists |
| utils.py | Date parsing, ID gen, lang detect, LaTeX escaping, LTR tagging |
| storage.py | JSON persistence, image downloader |
| crawlers/base.py | Shared item normalization |
| crawlers/web.py | RSS via feedparser |
| crawlers/telegram.py | Telethon API mode |
| crawlers/telegram_web.py | Public web scraper, full pagination |
| latex/generator.py | Jinja2 rendering, grouping, stats |
| latex/template.tex.j2 | LuaLaTeX template (do not edit) |
| compiler.py | lualatex subprocess, dual-pass |

## Data Schema v1.0
- id, source, timestamp (ISO8601 UTC), title, content_text
- image_url, image_local_path, language (en|fa), rtl (bool)

## Telegram Web Pagination
- Fetches t.me/s/{channel}?before={message_id} in a loop with 0.5s inter-page delay
- Stops when oldest message timestamp < start_dt OR MAX_PAGES reached
- MAX_PAGES = 200 (config)
- Full pagination fully implemented with progress logging per page

## Text Rendering Pipeline (RTL items)
1. strip_emojis()
2. tag_ltr_in_rtl()   ← must run BEFORE escaping
3. escape_latex_rtl()

## Text Rendering Pipeline (LTR items)
1. strip_emojis()
2. escape_latex()

## Known Issues
- Telegram web scraper only works for public channels
- Color emoji not supported in PDF (monochrome Noto Emoji used as fallback)
- langdetect may misdetect short Persian texts
- LuaLaTeX always runs exactly PDF_PASSES=2 times; TOC/parts resolve on pass 2

## Fixes Applied
- S1: Full rebuild from scratch. All modules implemented.
- S2: HTML stripping from RSS summaries (clean_html)
- S2: Dual-pass LaTeX compilation logging
- S2: Telegram mode default changed to API (from web)
- S3: Fixed telegram_web.py full pagination loop + compiler.py dual-pass enforcement
