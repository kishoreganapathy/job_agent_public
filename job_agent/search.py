import httpx
from bs4 import BeautifulSoup
from ddgs import DDGS
import time
from .models import Job


def search_web(query: str, max_results: int = 8) -> list[Job]:
    """Search the open web with DuckDuckGo (no API key needed)."""
    jobs = []
    for timelimit in ("m", None):  # past month first, then any time
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(
                    query, region="in-en", max_results=max_results, timelimit=timelimit))
        except Exception as e:
            print(f"[search_web] '{query}' (timelimit={timelimit}) failed: {e}")
            time.sleep(2)
            continue

        for r in results:
            jobs.append(Job(
                title=r.get("title", ""),
                company="",
                url=r.get("href", ""),
                snippet=r.get("body", ""),
                source="web",
            ))
        if jobs:
            break
    return jobs


def search_remotive(keyword: str, limit: int = 10) -> list[Job]:
    """Remotive has a free public JSON API for remote jobs."""
    jobs = []
    try:
        resp = httpx.get(
            "https://remotive.com/api/remote-jobs",
            params={"search": keyword, "limit": limit},
            timeout=20,
        )
        resp.raise_for_status()
        for j in resp.json().get("jobs", []):
            text = BeautifulSoup(j.get("description", ""), "html.parser").get_text(" ")
            jobs.append(Job(
                title=j.get("title", ""),
                company=j.get("company_name", ""),
                url=j.get("url", ""),
                snippet=text[:2500],
                source="remotive",
            ))
    except Exception as e:
        print(f"[search_remotive] '{keyword}' failed: {e}")
    return jobs