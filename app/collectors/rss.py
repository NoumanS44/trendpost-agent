from datetime import datetime, timezone
import feedparser
import requests
from app.models import Trend


def fetch_feed(url: str, source: str, limit: int, ua: str) -> list[Trend]:
    # Pehle requests se laate hain taake User-Agent set ho (Reddit generic agent block karta hai)
    resp = requests.get(url, headers={"User-Agent": ua}, timeout=15)
    resp.raise_for_status()
    feed = feedparser.parse(resp.content)

    trends = []
    for rank, e in enumerate(feed.entries[:limit], start=1):
        published = None
        if getattr(e, "published_parsed", None):
            published = datetime(*e.published_parsed[:6], tzinfo=timezone.utc)
        elif getattr(e, "updated_parsed", None):
            published = datetime(*e.updated_parsed[:6], tzinfo=timezone.utc)
        trends.append(Trend(
            title=e.get("title", "").strip(),
            url=e.get("link", ""),
            source=source,
            rank=rank,
            published=published,
        ))
    return trends