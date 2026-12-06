import hashlib
import json

from .config import SEEN_PATH


def job_id(url: str) -> str:
    return hashlib.sha1(url.split("?")[0].encode()).hexdigest()[:16]


def load_seen() -> set[str]:
    if SEEN_PATH.exists():
        return set(json.loads(SEEN_PATH.read_text()))
    return set()


def save_seen(seen: set[str]) -> None:
    SEEN_PATH.parent.mkdir(parents=True, exist_ok=True)
    # keep only the latest 2000 so the file stays small
    SEEN_PATH.write_text(json.dumps(sorted(seen)[-2000:], indent=1))