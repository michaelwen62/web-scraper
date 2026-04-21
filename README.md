# Web Scraper

A recursive web scraper that crawls an entire domain from a starting URL and saves the content locally.

## Requirements

- Python 3.10+
- macOS / Linux / Windows

## Setup

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/web-scraper.git
cd web-scraper

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
python main.py <url> [options]
```

### Examples

```bash
# Scrape an entire site
python main.py https://example.com

# Ignore robots.txt (use responsibly)
python main.py https://example.com --no-robots

# Limit to 50 pages with a faster crawl speed
python main.py https://example.com --max-pages 50 --delay 0.5

# Save output to a custom directory
python main.py https://example.com --output ~/scraped-sites

# Verbose logging
python main.py https://example.com --verbose
```

### Options

| Flag | Default | Description |
|---|---|---|
| `-o`, `--output` | `./output` | Directory to save scraped content |
| `-d`, `--delay` | `1.0` | Seconds to wait between requests |
| `-m`, `--max-pages` | unlimited | Maximum number of pages to scrape |
| `--no-robots` | off | Ignore the site's `robots.txt` |
| `-v`, `--verbose` | off | Show debug-level logs |

## Output Structure

Each scrape saves files under `output/<domain>/`:

```
output/
└── example.com/
    ├── index.json        ← index of all scraped pages
    ├── html/             ← raw HTML of each page
    ├── text/             ← plain text extracted from each page
    └── meta/             ← JSON with title, links, images, and meta tags
```

## Notes

- The scraper only follows links within the same domain — it won't wander to external sites.
- It respects `robots.txt` by default. Use `--no-robots` to override, but do so responsibly.
- Keep `--delay` at `1.0` or higher to avoid hammering servers.
- Press `Ctrl+C` at any time to stop — progress already saved will be kept.
