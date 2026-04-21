from dataclasses import dataclass, field
from typing import Optional


@dataclass
class PageData:
    url: str
    status_code: int
    title: str
    text: str
    html: str
    links: list[str] = field(default_factory=list)
    images: list[str] = field(default_factory=list)
    meta: dict = field(default_factory=dict)


def parse_page(url, response, soup) -> PageData:
    title = ""
    if soup.title and soup.title.string:
        title = soup.title.string.strip()

    # Strip scripts/styles before extracting text
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator="\n", strip=True)

    links = [
        a["href"] for a in soup.find_all("a", href=True)
        if not a["href"].startswith(("mailto:", "tel:", "javascript:", "#"))
    ]

    images = [img.get("src", "") for img in soup.find_all("img") if img.get("src")]

    meta = {}
    for tag in soup.find_all("meta"):
        name = tag.get("name") or tag.get("property", "")
        content = tag.get("content", "")
        if name and content:
            meta[name] = content

    return PageData(
        url=url,
        status_code=response.status_code,
        title=title,
        text=text,
        html=response.text,
        links=links,
        images=images,
        meta=meta,
    )
