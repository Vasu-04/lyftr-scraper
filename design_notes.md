\# Design Notes — Lyftr AI Scraper (MVP)



\## Goals

\- Produce a reproducible MVP that the grader can run locally.

\- Prioritize reliability: static-first scraping, fall back to browser rendering only when necessary.

\- Provide a clear JSON structure with `meta`, `sections`, `interactions`, and `errors`.



\## Architecture

\- \*\*FastAPI\*\* serves endpoints and a small Jinja2 frontend.

\- \*\*Static scraping\*\*: `httpx` fetch + `BeautifulSoup` (lxml parser).

\- \*\*Dynamic scraping\*\*: `playwright` (async API). Uses ProactorEventLoop on Windows to support subprocess creation.

\- \*\*Decision heuristic\*\*: fallback to Playwright when static extraction yields 0 sections or combined text length < 200 chars.



\## Playwright \& Windows notes

\- Playwright requires browser binaries. Install them with:



