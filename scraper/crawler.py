import time
import logging
from collections import deque
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class Crawler:
    def __init__(self, base_url, delay=1.0, max_pages=None, respect_robots=True, user_agent="WebScraper/1.0"):
        self.base_url = base_url
        self.base_domain = urlparse(base_url).netloc
        self.delay = delay
        self.max_pages = max_pages
        self.user_agent = user_agent
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})
        self.visited = set()
        self.robots = None

        if respect_robots:
            self._load_robots(base_url)

    def _load_robots(self, url):
        parsed = urlparse(url)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
        self.robots = RobotFileParser()
        self.robots.set_url(robots_url)
        try:
            self.robots.read()
        except Exception:
            self.robots = None

    def _is_allowed(self, url):
        if self.robots is None:
            return True
        return self.robots.can_fetch(self.user_agent, url)

    def _is_same_domain(self, url):
        return urlparse(url).netloc == self.base_domain

    def _extract_links(self, soup, current_url):
        links = set()
        for tag in soup.find_all("a", href=True):
            href = tag["href"].strip()
            if not href or href.startswith(("mailto:", "tel:", "javascript:", "#")):
                continue
            full_url = urljoin(current_url, href)
            parsed = urlparse(full_url)
            clean_url = parsed._replace(fragment="").geturl()
            if self._is_same_domain(clean_url):
                links.add(clean_url)
        return links

    def crawl(self, on_page=None):
        queue = deque([self.base_url])
        count = 0

        while queue:
            if self.max_pages and count >= self.max_pages:
                logger.info(f"Reached max pages limit ({self.max_pages})")
                break

            url = queue.popleft()
            if url in self.visited:
                continue
            if not self._is_allowed(url):
                logger.info(f"Blocked by robots.txt: {url}")
                continue

            self.visited.add(url)

            try:
                logger.info(f"Fetching [{count + 1}]: {url}")
                response = self.session.get(url, timeout=10)
                response.raise_for_status()
            except requests.RequestException as e:
                logger.warning(f"Failed to fetch {url}: {e}")
                continue

            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type:
                logger.debug(f"Skipping non-HTML: {url}")
                continue

            soup = BeautifulSoup(response.text, "lxml")
            count += 1

            if on_page:
                on_page(url, response, soup)

            for link in self._extract_links(soup, url):
                if link not in self.visited:
                    queue.append(link)

            if self.delay > 0:
                time.sleep(self.delay)

        logger.info(f"Crawl complete. Pages visited: {count}")
        return count
