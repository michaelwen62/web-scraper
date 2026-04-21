#!/usr/bin/env python3
import argparse
import logging
import sys
from urllib.parse import urlparse

from scraper import Crawler, parse_page, Storage


def main():
    parser = argparse.ArgumentParser(
        description="Web scraper — point it at a URL and scrape everything on that domain."
    )
    parser.add_argument("url", help="Starting URL to scrape")
    parser.add_argument("-o", "--output", default="output", help="Output directory (default: ./output)")
    parser.add_argument("-d", "--delay", type=float, default=1.0, help="Delay between requests in seconds (default: 1.0)")
    parser.add_argument("-m", "--max-pages", type=int, default=None, help="Max pages to scrape (default: unlimited)")
    parser.add_argument("--no-robots", action="store_true", help="Ignore robots.txt")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose logging")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )

    url = args.url
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    domain = urlparse(url).netloc
    storage = Storage(args.output)

    def on_page(page_url, response, soup):
        page = parse_page(page_url, response, soup)
        storage.save(page)
        print(f"  Saved: {page.title or page_url}")

    print(f"\nScraping: {url}")
    print(f"Output:   {args.output}/{domain}/")
    print(f"Delay:    {args.delay}s between requests")
    if args.max_pages:
        print(f"Limit:    {args.max_pages} pages")
    print()

    crawler = Crawler(
        base_url=url,
        delay=args.delay,
        max_pages=args.max_pages,
        respect_robots=not args.no_robots,
    )

    try:
        total = crawler.crawl(on_page=on_page)
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
        total = len(crawler.visited)

    if total == 0:
        print("\nNo pages scraped.")
        if not args.no_robots:
            print("The site's robots.txt may be blocking access. Try --no-robots to override.")
        return

    storage.save_index(domain)

    print(f"\nDone. {total} pages scraped.")
    print(f"Output saved to: {args.output}/{domain}/")
    print(f"  html/   — raw HTML files")
    print(f"  text/   — extracted plain text")
    print(f"  meta/   — metadata + links as JSON")
    print(f"  index.json — full page index")


if __name__ == "__main__":
    main()
