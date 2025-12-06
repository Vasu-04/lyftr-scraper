# main.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, HttpUrl
from datetime import datetime, timezone
import traceback
import asyncio

from scraper.static_scraper import static_scrape
from scraper.playwright_scraper import playwright_scrape_async

app = FastAPI()
templates = Jinja2Templates(directory="templates")

class ScrapeRequest(BaseModel):
    url: HttpUrl

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/scrape")
async def scrape(body: ScrapeRequest):
    url = str(body.url)
    result = {
        "url": url,
        "scrapedAt": datetime.now(timezone.utc).isoformat(),
        "meta": {"title": "", "description": "", "language": "", "canonical": None},
        "sections": [],
        "interactions": {"clicks": [], "scrolls": 0, "pages": []},
        "errors": [],
    }
    try:
        static_data = static_scrape(url)
        result["meta"].update(static_data.get("meta", {}))
        result["sections"].extend(static_data.get("sections", []))
        result["interactions"]["pages"].extend(static_data.get("pages", []))
    except Exception as e:
        result["errors"].append({"message": f"Static error: {str(e)}", "phase": "fetch"})

    # heuristic for fallback
    total_text = " ".join([s.get("content", {}).get("text","") for s in result["sections"]])
    if len(result["sections"]) == 0 or len(total_text) < 200:
        try:
            js_data = await playwright_scrape_async(url)
            if js_data.get("sections"):
                result["meta"].update(js_data.get("meta", {}))
                result["sections"] = js_data.get("sections", result["sections"])
            # merge interactions/errors
            for k in ("clicks","pages"):
                result["interactions"][k].extend(js_data.get("interactions", {}).get(k, []))
            result["interactions"]["scrolls"] += js_data.get("interactions", {}).get("scrolls", 0)
            result["errors"].extend(js_data.get("errors", []))
        except Exception as e:
            tb = traceback.format_exc()
            result["errors"].append({"message": f"Playwright error: {str(e)}", "trace": tb})

    return JSONResponse({"result": result})