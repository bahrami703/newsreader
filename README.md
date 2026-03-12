# News Crawler & LaTeX PDF Generator

Automated multi-source news aggregation with bilingual support (EN/FA) and PDF generation via LuaLaTeX.

## Installation

```bash
pip install -r requirements.txt
```

## Setup

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Configure `.env`:
   ```bash
   TELEGRAM_API_ID=your_id
   TELEGRAM_API_HASH=your_hash
   TELEGRAM_PHONE=+1234567890
   TELEGRAM_MODE=api          # or "web" for public scraping
   REPORT_TZ=Asia/Tehran
   ```

3. (Optional) For Telegram API mode, authenticate:
   ```bash
   python3 main.py --start-date 2024-01-01 --end-date 2024-01-02 --skip-compile
   ```
   This will create `session.session` for future runs.

## Usage

### Single Report
```bash
python3 main.py \
  --start-date 2024-03-11 \
  --end-date 2024-03-12 \
  --mode text \
  --out report_march_11
```

### Daily Report
```bash
./daily_report.sh
```

### Options
- `--start-date` (required): ISO 8601 format `YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SSZ`
- `--end-date` (required): ISO 8601 format
- `--mode text` (default): Text only
- `--mode text-image`: Include article images
- `--out STEM`: PDF output filename (default: `output`)
- `--skip-crawl`: Reuse existing `data.json`
- `--skip-compile`: Generate `.tex` only (no PDF)

## Sources

### Telegram Channels (API mode)
- Wire Witness, Intel Slava, Entekhab
- BBC Persian, Iran International, VahidOnline
- DW Persian, The Defender Dome, Iran Monitor

### RSS Feeds
- CNN, BBC, Associated Press, FoxNews
- Iran International Site, Axios

## Output

- `output/{stem}.tex` — LaTeX source
- `output/{stem}.pdf` — Compiled PDF
- `output/data.json` — Raw crawled items
- `output/images/` — Downloaded article images

## Modes

### API Mode (`TELEGRAM_MODE=api`)
- Requires Telegram API credentials
- Downloads from private channels (with access)
- Creates `session.session` for authentication
- More complete message history

### Web Mode (`TELEGRAM_MODE=web`)
- No credentials needed
- Public channels only
- Full pagination (up to 200 pages)
- Fast, no authentication delays

## Architecture

| Module | Purpose |
|---|---|
| `main.py` | CLI orchestration |
| `config.py` | Constants, source lists |
| `utils.py` | Date parsing, LaTeX escaping, LTR tagging |
| `storage.py` | JSON persistence, image download |
| `crawlers/web.py` | RSS feed parsing |
| `crawlers/telegram.py` | Telethon API client |
| `crawlers/telegram_web.py` | Public web scraper + pagination |
| `latex/generator.py` | Jinja2 rendering, grouping |
| `compiler.py` | lualatex dual-pass compilation |

## Features

- ✅ Full pagination for Telegram web (200 pages max)
- ✅ Bilingual support: Persian (RTL) + English (LTR)
- ✅ LTR fragment tagging in RTL text (URLs, handles, hashtags)
- ✅ Automatic emoji stripping/demojizing
- ✅ Image embedding (text-image mode)
- ✅ Dual-pass PDF compilation for TOC/references
- ✅ Language auto-detection
- ✅ Item deduplication
- ✅ HTML stripping from RSS summaries

## Requirements

- Python 3.9+
- LuaTeX (TeX Live)
  ```bash
  # macOS
  brew install texlive
  
  # Ubuntu/Debian
  sudo apt install texlive-full
  ```

## Known Limitations

- Telegram API mode requires valid credentials and 2FA handling
- Telegram web scraper only works for public channels
- Color emoji not supported in PDF (fallback to monochrome)
- `langdetect` may misdetect short Persian texts
- Google News sources show article titles/summaries from aggregator

## Troubleshooting

**"lualatex not found"**
- Install TeX Live: `brew install texlive` or `apt install texlive-full`

**"Telegram auth failed"**
- Check `.env` TELEGRAM_API_ID/HASH values
- For API mode, ensure phone number is correct
- Delete `session.session` to re-authenticate

**"HTTP 429 (rate limit)"**
- Web mode automatically retries with backoff
- Consider increasing `REQUEST_TIMEOUT` in `config.py`

**Messy PDF output**
- Verify TeX fonts are installed: `fc-list | grep -i "vazir\|niloofar"`
- Install Persian fonts: `brew cask install font-vazir` (macOS)
