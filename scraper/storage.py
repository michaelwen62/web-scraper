import json
import re
from pathlib import Path
from urllib.parse import urlparse

from .parser import PageData


def _url_to_path(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path.strip("/") or "index"
    path = re.sub(r"[^\w\-./]", "_", path)
    if not path.endswith(".html"):
        path = path.rstrip("/") + "/index" if parsed.path.endswith("/") else path
    return path


class Storage:
    def __init__(self, output_dir: str):
        self.root = Path(output_dir)
        self.root.mkdir(parents=True, exist_ok=True)
        self.index: list[dict] = []

    def save(self, page: PageData):
        rel_path = _url_to_path(page.url)
        domain = urlparse(page.url).netloc

        html_path = self.root / domain / "html" / (rel_path + ".html")
        text_path = self.root / domain / "text" / (rel_path + ".txt")
        meta_path = self.root / domain / "meta" / (rel_path + ".json")

        for p in [html_path, text_path, meta_path]:
            p.parent.mkdir(parents=True, exist_ok=True)

        html_path.write_text(page.html, encoding="utf-8")
        text_path.write_text(page.text, encoding="utf-8")
        meta_path.write_text(
            json.dumps({
                "url": page.url,
                "status_code": page.status_code,
                "title": page.title,
                "links": page.links,
                "images": page.images,
                "meta": page.meta,
            }, indent=2),
            encoding="utf-8",
        )

        self.index.append({"url": page.url, "title": page.title, "path": str(rel_path)})

    def save_index(self, domain: str):
        if not self.index:
            return
        index_path = self.root / domain / "index.json"
        index_path.parent.mkdir(parents=True, exist_ok=True)
        index_path.write_text(json.dumps(self.index, indent=2), encoding="utf-8")
