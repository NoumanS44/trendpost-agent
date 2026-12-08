from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from app.core.config import settings
from app.collectors import hackernews, reddit
from app.collectors.rss import fetch_feed


def _safe(name, fn, *args):
    """Ek source fail ho to baaki chalte rahein."""
    try:
        res = fn(*args)
        print(f"[Collect] {name}: {len(res)} items")
        return res
    except Exception as e:
        print(f"[Collect] {name} FAILED: {type(e).__name__}: {e}")
        return []


def collect_all():
    ua = settings["collection"]["user_agent"]
    src = settings["sources"]
    tasks = []   # (name, fn, args)

    if src["hackernews"]["enabled"]:
        tasks.append(("hackernews", hackernews.fetch, (src["hackernews"], ua)))

    if src["reddit"]["enabled"]:
        for url, name, limit, ua_ in reddit.fetch(src["reddit"], ua):
            tasks.append((name, fetch_feed, (url, name, limit, ua_)))

    if src["rss"]["enabled"]:
        for f in src["rss"]["feeds"]:
            name = f"rss/{f['name']}"
            tasks.append((name, fetch_feed, (f["url"], name, src["rss"]["limit"], ua)))

    # Sab sources parallel (I/O wait hai, threads kaafi hain)
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = [ex.submit(_safe, n, fn, *a) for n, fn, a in tasks]
        results = [f.result() for f in futures]

    trends = [t for group in results for t in group if t.title and t.url]

    # Purane items hatao (published pata ho to hi)
    cutoff = datetime.now(timezone.utc) - timedelta(hours=settings["collection"]["max_age_hours"])
    fresh = [t for t in trends if t.published is None or t.published >= cutoff]
    print(f"[Collect] total {len(trends)} -> fresh {len(fresh)}")
    return fresh