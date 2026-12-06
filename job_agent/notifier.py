import html

import httpx

from .config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


def send_telegram(text: str) -> bool:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    resp = httpx.post(url, json={
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": False,
    }, timeout=20)
    if resp.status_code != 200:
        print(f"[telegram] failed: {resp.status_code} {resp.text}")
    return resp.status_code == 200


def format_job_message(r, url: str, source: str) -> str:
    e = html.escape
    return (
        f"🎯 <b>{e(r.title)}</b> ({r.score}/100)\n"
        f"🏢 {e(r.company)}\n"
        f"📍 {e(r.location)}\n\n"
        f"💡 {e(r.reason)}\n\n"
        f"🔗 {e(url)}\n"
        f"<i>source: {e(source)}</i>"
    )