import argparse
import time

from .config import (INTERESTS_PATH, MAX_JOBS_PER_RUN, MIN_SCORE,
                     REMOTE_KEYWORDS, WEB_QUERIES)
from .matcher import build_chain
from .notifier import format_job_message, send_telegram
from .search import search_remotive, search_web
from .storage import job_id, load_seen, save_seen
from .verify import has_scam_signals, verify_link


def run(dry_run: bool = False) -> None:
    if not INTERESTS_PATH.exists() or not INTERESTS_PATH.read_text().strip():
        raise SystemExit("data/interests.txt is missing or empty")
    interests = INTERESTS_PATH.read_text()

    seen = load_seen()
    chain = build_chain()

    # 1. SEARCH
    candidates = []
    for q in WEB_QUERIES:
        candidates += search_web(q)
    for kw in REMOTE_KEYWORDS:
        candidates += search_remotive(kw)
    print(f"Found {len(candidates)} raw results")
    if not candidates:
        print("ERROR: search returned nothing")
        raise SystemExit(1)

    # 2. DEDUPE
    fresh, ids_this_run = [], set()
    for job in candidates:
        jid = job_id(job.url)
        if job.url and jid not in seen and jid not in ids_this_run:
            ids_this_run.add(jid)
            fresh.append((jid, job))
    fresh = fresh[:MAX_JOBS_PER_RUN]
    print(f"{len(fresh)} new jobs to check")

    sent, failures = 0, 0
    for jid, job in fresh:
        seen.add(jid)

        # 3. VERIFY
        ok, page_text = verify_link(job.url)
        if not ok:
            print(f"  skip (dead link): {job.url}")
            continue
        text = page_text or job.snippet
        if has_scam_signals(text):
            print(f"  skip (scam signals): {job.url}")
            continue

        # 4. REASON
        try:
            r = chain.invoke({"interests": interests, "url": job.url, "job_text": text})
        except Exception as e:
            print(f"  LLM error: {e}")
            time.sleep(5)
            continue
        print(f"  {r.score:>3} | {r.is_real_job_posting} | {r.title} @ {r.company}")

        # 5. ACT
        if r.is_real_job_posting and r.score >= MIN_SCORE:
            msg = format_job_message(r, job.url, job.source)
            if dry_run:
                print("--- would send ---\n" + msg + "\n")
            elif not send_telegram(msg):
                failures += 1
            sent += 1
        time.sleep(2)

    save_seen(seen)
    print(f"Done. Sent {sent} job(s).")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true",
                        help="print matches instead of sending to Telegram")
    run(dry_run=parser.parse_args().dry_run)