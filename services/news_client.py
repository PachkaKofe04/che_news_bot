from typing import List, Dict
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET

import httpx
from pytz import timezone

from config import settings


ALLOWED_KEYWORDS = {
    "город",
    "челябинск",
    "страна",
    "россия",
}

BLOCKED_KEYWORDS = {
    "мода",
    "стиль",
    "fashion",
    "beauty",
    "лук",
    "луки",
    "платье",
    "юбка",
    "косметика",
    "макияж",
    "уход за кожей",
    "гардероб",
    "одежда",
    "обувь",
    "аксессуары",
    "стилист",
    "подиум",
}

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
}


def _norm(text: str) -> str:
    return (text or "").strip().lower()


def _has_allowed(text: str) -> bool:
    t = _norm(text)
    return any(word in t for word in ALLOWED_KEYWORDS)


def _has_blocked(text: str) -> bool:
    t = _norm(text)
    return any(word in t for word in BLOCKED_KEYWORDS)


async def fetch_news(limit: int = 5) -> List[Dict[str, str]]:
    """
    Возвращает список словарей: {"title": ..., "link": ...}
    """
    if not settings.rss_url:
        return []

    # 1. Тянем RSS
    try:
        async with httpx.AsyncClient(timeout=10.0, headers=DEFAULT_HEADERS) as client:
            resp = await client.get(settings.rss_url)
            resp.raise_for_status()
            content = resp.content
    except Exception:
        return []

    # 2. Парсим XML с учётом default namespace
    try:
        root = ET.fromstring(content)
    except Exception:
        return []

    # вытащим namespace из тега <rss ...>
    # пример: "{http://backend.userland.com/rss2}rss"
    ns = ""
    if root.tag.startswith("{"):
        ns = root.tag[1:].split("}", 1)[0]

    def q(name: str) -> str:
        """qualified name с учётом namespace"""
        return f"{{{ns}}}{name}" if ns else name

    tzinfo = timezone(settings.timezone)
    now = datetime.now(tzinfo)
    today = now.date()
    yesterday = (now - timedelta(days=1)).date()

    raw_items = []

    # 3. Берём ВСЕ <item> в этом namespace
    for item in root.findall(f".//{q('item')}"):
        title_el = item.find(q("title"))
        link_el = item.find(q("link"))
        pub_el = item.find(q("pubDate"))
        desc_el = item.find(q("description"))

        title = title_el.text.strip() if title_el is not None and title_el.text else ""
        link = link_el.text.strip() if link_el is not None and link_el.text else ""
        description = ""
        if desc_el is not None and desc_el.text:
            description = desc_el.text.strip()

        if not title or not link:
            continue

        pub_date = None
        if pub_el is not None and pub_el.text:
            try:
                dt = parsedate_to_datetime(pub_el.text)
                if dt.tzinfo is None:
                    dt = tzinfo.localize(dt)
                dt = dt.astimezone(tzinfo)
                pub_date = dt
            except Exception:
                pub_date = None

        text = f"{title} {description}"

        raw_items.append(
            {
                "title": title,
                "link": link,
                "text": text,
                "pub_date": pub_date,
            }
        )

    if not raw_items:
        # если и тут 0 — значит реально лента пустая или формат другой
        return []

    # 4. фильтр по дате: сегодня + вчера
    date_filtered = []
    for item in raw_items:
        dt = item["pub_date"]
        if dt is None:
            date_filtered.append(item)
        else:
            if dt.date() in (today, yesterday):
                date_filtered.append(item)

    base = date_filtered if date_filtered else raw_items

    # 5. сначала — с нужными словами и без шлака
    preferred = [
        i for i in base
        if _has_allowed(i["text"]) and not _has_blocked(i["text"])
    ]

    if preferred:
        final_source = preferred
    else:
        non_blocked = [i for i in base if not _has_blocked(i["text"])]
        final_source = non_blocked if non_blocked else base

    # 6. нарезаем до limit, только title+link наружу
    result = []
    for item in final_source[:limit]:
        result.append(
            {
                "title": item["title"],
                "link": item["link"],
            }
        )

    return result
