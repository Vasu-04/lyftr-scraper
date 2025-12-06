# scraper/parser.py
from bs4 import BeautifulSoup, Tag
from urllib.parse import urljoin
import hashlib

def make_id(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]

def extract_links(el, base_url):
    out = []
    for a in el.find_all("a", href=True):
        href = urljoin(base_url, a["href"])
        text = a.get_text(strip=True)
        out.append({"text": text, "href": href})
    return out

def extract_images(el, base_url):
    out = []
    for img in el.find_all("img", src=True):
        src = urljoin(base_url, img["src"])
        alt = img.get("alt","")
        out.append({"src": src, "alt": alt})
    return out

def extract_lists(el):
    lists = []
    for ul in el.find_all(["ul","ol"]):
        items = [li.get_text(strip=True) for li in ul.find_all("li")]
        if items:
            lists.append(items)
    return lists

def parse_sections(soup: BeautifulSoup, base_url: str):
    sections = []
    candidates = soup.find_all(["main","section","header","nav","footer"])
    if not candidates:
        candidates = soup.find_all("div", recursive=True)[:10]

    for idx, el in enumerate(candidates):
        if not isinstance(el, Tag):
            continue
        text = el.get_text(separator=" ", strip=True)
        if not text or len(text) < 5:
            continue
        headings = [h.get_text(strip=True) for h in el.find_all(["h1","h2","h3"])]
        label = headings[0] if headings else " ".join(text.split()[:7])
        content = {
            "headings": headings,
            "text": text,
            "links": extract_links(el, base_url),
            "images": extract_images(el, base_url),
            "lists": extract_lists(el),
            "tables": []
        }
        raw_html = str(el)[:2000]
        truncated = len(str(el)) > len(raw_html)
        section = {
            "id": f"sec-{make_id(label+str(idx))}",
            "type": "section",
            "label": label,
            "sourceUrl": base_url,
            "content": content,
            "rawHtml": raw_html,
            "truncated": truncated
        }
        sections.append(section)
    return sections