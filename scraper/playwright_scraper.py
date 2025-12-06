# scraper/playwright_scraper.py (ASYNC, Windows-friendly)
import sys
import asyncio
import traceback


# On Windows we must use the ProactorEventLoop so asyncio.create_subprocess_exec is supported.
# Set it early before any Playwright async subprocess is created.
if sys.platform.startswith("win"):
    try:
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    except Exception:
        # if already set or not available, ignore
        pass

from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from .parser import parse_sections
import time



COMMON_CLICK_SELECTORS = [
    "button[aria-controls]", "button:has-text('Load more')", "button:has-text('Show more')",
    "button:has-text('More')", "a:has-text('Next')"
]

async def playwright_scrape_async(url: str):
    result_meta = {}
    sections = []
    interactions = {"clicks": [], "scrolls": 0, "pages": [url]}
    errors = []

    try:
        async with async_playwright() as p:
            browser = await p.firefox.launch(headless=True)
            ctx = await browser.new_context()
            page = await ctx.new_page()

            await page.goto(url, wait_until="networkidle", timeout=20000)

            clicked = []
            for sel in COMMON_CLICK_SELECTORS:
                try:
                    els = await page.query_selector_all(sel)
                    if els:
                        await els[0].click(timeout=3000)
                        clicked.append(sel)
                        await asyncio.sleep(1)
                except:
                    continue

            interactions["clicks"].extend(clicked)

            for i in range(3):
                await page.evaluate("() => window.scrollBy(0, window.innerHeight)")
                interactions["scrolls"] += 1
                await asyncio.sleep(1.2)

            html = await page.content()
            soup = BeautifulSoup(html, "lxml")

            title = soup.title.string.strip() if soup.title and soup.title.string else ""

            desc_tag = soup.find("meta", attrs={"name":"description"}) or \
                       soup.find("meta", attrs={"property":"og:description"})

            description = desc_tag["content"].strip() if desc_tag and desc_tag.get("content") else ""

            canonical = None
            link_can = soup.find("link", rel="canonical")
            if link_can and link_can.get("href"):
                canonical = urljoin(url, link_can["href"])

            result_meta = {
                "title": title,
                "description": description,
                "language": soup.html.attrs.get("lang", "") if soup.html else "",
                "canonical": canonical
            }

            sections = parse_sections(soup, base_url=url)

            await browser.close()

    except Exception as e:
    	errors.append({
        	"message": str(e),
        	"phase": "render",
        	"trace": traceback.format_exc()
    	})

    return {
        "meta": result_meta,
        "sections": sections,
        "interactions": interactions,
        "errors": errors
    }