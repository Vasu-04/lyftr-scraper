# Lyftr AI — Universal Website Scraper (MVP)

## Overview
This project is a minimal full-stack website scraper built for the Lyftr AI assignment. It supports both static and dynamic scraping using a “static-first, Playwright-fallback” approach.

- Static scraping: `httpx` + `BeautifulSoup` + `lxml`
- Dynamic scraping: `Playwright` (async API)
- Backend: `FastAPI`
- Frontend: simple Jinja2 template served at `/` with a small UI:
  - Input box to enter URL
  - “Scrape” button
  - Shows extracted sections
  - “Download JSON” button to download results

The scraper:
1. Tries static HTML extraction first.
2. If content is too small or empty, it falls back to Playwright.
3. Playwright renders the page, performs light interactions (clicks + scrolls), and then we parse the rendered HTML.

This project is tested on **Windows with Python 3.11**. On Windows, always run uvicorn **without** `--reload` when using Playwright.

---

## Setup (Windows, step by step)

1. Open Command Prompt.

2. Go to the project folder (adjust the path to where your folder actually is):
   ```bat
   cd %USERPROFILE%\OneDrive\Desktop\lyftr-scraper

3. Create and activate a virtual environment:
   ```bat
   python -m venv .venv
   .\.venv\Scripts\activate

  You should now see (.venv) at the beginning of your command prompt line.

4. Upgrade pip (recommended):
   ```bat
   python -m pip install --upgrade pip

5. Install dependencies:
   ```bat
   pip install -r requirements.txt

6. Install Playwright browser binaries (Chromium, Firefox, WebKit):
   ```bat
   python -m playwright install

7. Start the FastAPI server (IMPORTANT: no --reload on Windows, Playwright + reload can cause asyncio subprocess issues):
   ```bat
   uvicorn main:app --port 8000

8. Open the frontend in your browser:
   ```bat
   http://127.0.0.1:8000

9. In the UI:
   - Type/paste a URL (for example: https://example.com or a Wikipedia page).
   - Click Scrape.
   - Wait for the result.
   - Click Download JSON to save the output (e.g. scrape_example.json).