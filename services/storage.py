import json
from pathlib import Path
from typing import List

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
DATA_DIR.mkdir(exist_ok=True)

SUBSCRIBERS_FILE = DATA_DIR / "subscribers.json"


def _load_subscribers() -> List[int]:
    if not SUBSCRIBERS_FILE.exists():
        return []
    try:
        with SUBSCRIBERS_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return list(map(int, data))
    except Exception:
        return []


def _save_subscribers(subscribers: List[int]) -> None:
    with SUBSCRIBERS_FILE.open("w", encoding="utf-8") as f:
        json.dump(subscribers, f, ensure_ascii=False, indent=2)


def add_subscriber(chat_id: int) -> None:
    subs = _load_subscribers()
    if chat_id not in subs:
        subs.append(chat_id)
        _save_subscribers(subs)


def remove_subscriber(chat_id: int) -> None:
    subs = _load_subscribers()
    if chat_id in subs:
        subs.remove(chat_id)
        _save_subscribers(subs)


def get_all_subscribers() -> List[int]:
    return _load_subscribers()
