from app.collectors.rss import fetch_feed


def fetch(cfg: dict, ua: str):
    """Har subreddit ke 'top of the day' ki RSS feed."""
    jobs = []
    for sub in cfg["subreddits"]:
        url = f"https://www.reddit.com/r/{sub}/top/.rss?t=day"
        jobs.append((url, f"reddit/{sub}", cfg["limit"], ua))
    return jobs