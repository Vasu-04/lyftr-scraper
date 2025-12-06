# scraper/static_scraper.py
import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from .parser import parse_sections

def static_scrape(url: str):
    resp = httpx.get(url, timeout=15.0, follow_redirects=True)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    meta = {
        "title": (soup.title.string.strip() if soup.title and soup.title.string else ""),
        "description": "",
        "language": soup.html.attrs.get("lang", "") if soup.html else "",
        "canonical": None
    }

    desc_tag = soup.find("meta", attrs={"name":"description"}) or soup.find("meta", attrs={"property":"og:description"})
    if desc_tag and desc_tag.get("content"):
        meta["description"] = desc_tag["content"].strip()

    link_can = soup.find("link", rel="canonical")
    if link_can and link_can.get("href"):
        meta["canonical"] = urljoin(url, link_can["href"])

    sections = parse_sections(soup, base_url=url)
    return {"meta": meta, "sections": sections, "pages": [url]}