import httpx
from bs4 import BeautifulSoup

SCAM_PHRASES = [
    "registration fee", "security deposit", "pay to apply", "processing fee",
    "training fee", "send money", "whatsapp only", "no interview required",
]

HEADERS = {"User-Agent": "Mozilla/5.0 (personal job agent)"}


def has_scam_signals(text: str) -> bool:
    low = text.lower()
    return any(p in low for p in SCAM_PHRASES)


def verify_link(url: str) -> tuple[bool, str]:
    """Return (is_ok, page_text). Fetches the page to prove the link is alive."""
    try:
        resp = httpx.get(url, headers=HEADERS, follow_redirects=True, timeout=20)
    except Exception:
        return False, ""

    # Some sites (LinkedIn etc.) block bots with 403/429/999: link exists, can't read it.
    if resp.status_code in (403, 429, 999):
        return True, ""
    if resp.status_code >= 400:
        return False, ""

    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()
    text = " ".join(soup.get_text(" ").split())[:3500]
    return True, text