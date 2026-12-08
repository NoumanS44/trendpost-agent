from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import requests
from app.models import Trend

BASE = "https://hacker-news.firebaseio.com/v0"


def fetch(cfg: dict, ua: str) -> list[Trend]:
    headers = {"User-Agent": ua}
    ids = requests.get(f"{BASE}/topstories.json", headers=headers, timeout=10).json()
    ids = ids[: cfg["limit"]]

    def get_item(i):
        try:
            return requests.get(f"{BASE}/item/{i}.json", headers=headers, timeout=10).json()
        except Exception:
            return None

    with ThreadPoolExecutor(max_workers=8) as ex:
        items = list(ex.map(get_item, ids))

    trends = []
    for rank, it in enumerate(items, start=1):
        if not it or it.get("type") != "story" or not it.get("title"):
            continue
        trends.append(Trend(
            title=it["title"],
            url=it.get("url") or f"https://news.ycombinator.com/item?id={it['id']}",
            source="hackernews",
            engagement=int(it.get("score", 0)),
            rank=rank,
            published=datetime.fromtimestamp(it["time"], tz=timezone.utc),
        ))
    return trends