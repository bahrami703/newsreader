# Agent Memory File

## Project Summary
Automated multi-source news aggregation system that crawls Telegram channels and RSS feeds to generate bilingual (English/Persian) PDF reports using LuaLaTeX. Supports both authenticated API access and public web scraping modes. Produces richly formatted PDFs with deduplication, image embedding, and proper bilingual text rendering.

## Non-Negotiable Rules
- Zero docstrings or inline comments in Python files
- `config.py` and `latex/template.tex.j2` are frozen — never modify unless user explicitly says so
- All configurable values live only in `config.py` — never hardcode elsewhere
- All file paths use `pathlib.Path` — never `os.path` or raw strings
- Error handling: always catch specific exceptions, never bare `except:`
- Print warnings to stderr with `[WARN source: msg]` prefix
- Print fatal errors to stderr with `[ERROR msg]` prefix

## Architecture Snapshot
| Module | Purpose |
|---|---|
| main.py | CLI entry, orchestration |
| config.py | All constants, paths, source lists |
| utils.py | Date parsing, ID gen, lang detect, LaTeX escaping, LTR tagging |
| storage.py | JSON persistence, image downloader |
| crawlers/base.py | Shared item normalization |
| crawlers/web.py | RSS via feedparser + Google News cleanup |
| crawlers/telegram.py | Telethon API mode |
| crawlers/telegram_web.py | Public web scraper, full pagination |
| latex/generator.py | Jinja2 rendering, grouping, stats |
| compiler.py | lualatex subprocess, dual-pass |

**Critical Pipeline (RTL):** strip_emojis → tag_ltr_in_rtl → escape_latex_rtl  
**Critical Pipeline (LTR):** strip_emojis → escape_latex  
**ORDER IS CRITICAL:** tag_ltr_in_rtl must run before any escaping

## Data Schema
```
id: sha1(source + timestamp + text[:80])
source: display name from config
timestamp: ISO8601 UTC string
title: str
content_text: str
image_url: str | null
image_local_path: str | null
language: "en" | "fa"
rtl: bool
```

## Telegram Fetching
- Mode: public web scraper only (`t.me/s/{channel}`)
- No authentication, no API keys needed for web mode
- Pagination: loop `?before={message_id}` until `timestamp < start_dt` or `MAX_PAGES` hit
- `message_id` extracted from `data-post` attribute of `div.tgme_widget_message`
- Stop when oldest message on page is older than `start_dt`
- API mode uses Telethon with credentials from `.env`

## LaTeX Compilation
- Engine: `lualatex` only — never `pdflatex` or `xelatex`
- Must compile **exactly twice** (PDF_PASSES = 2) — TOC and `\part` numbering wrong after one pass
- `cwd` must be `OUTPUT_DIR` during compilation
- Cleanup `.aux` and `.log` after successful second pass

## Google News Cleanup
- Sources: CNN, Associated Press, Axios come via Google News RSS
- Raw entries contain: redirect URLs, HTML tags, duplicated titles, tracking params
- **Must apply in `crawlers/web.py` before `normalize_item()`:**
  - Strip all HTML tags from `content_text` and `title`
  - Follow redirect URL to get canonical article URL
  - Remove tracking parameters (`?utm_*`, `&source=*`, etc.)
  - Deduplicate title from body (if `content_text` starts with `title`, strip it)

## Known Issues & Limits
- Telegram web scraper: public channels only
- Color emoji unsupported in PDF — stripped or converted to text label
- `langdetect` may misdetect short texts — defaults to `"en"`
- Google News RSS entries are noisy — cleanup required (see section 7)

## Session Handoff Protocol
At the end of every session:
1. Update `sketch.md` → `## Sessions` with 2-sentence summary
2. Update `sketch.md` → `## Known Issues` to reflect current state
3. Update `agent.md` sections 6–8 if anything changed
4. Never stage `data.json`, `*.pdf`, `*.tex`, `*.aux`, `*.log` in git

## How to Start a New Session
1. `read agent.md` (this file)
2. `read sketch.md` (full architecture + session history)
3. `read config.py` (source of truth for all constants)
4. Ask user what they want to work on
