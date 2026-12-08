import math
from datetime import datetime, timezone
from app.processing.cluster import Cluster
from app.processing.text import tokenize

POSTED_SIMILARITY = 0.5


def score_cluster(c: Cluster) -> float:
    now = datetime.now(timezone.utc)

    n = len(c.sources)
    cross = 0 if n <= 1 else min(n - 1, 3) / 3 * 60          # 1 source = 0, 2 = 20, 3 = 40, 4+ = 60

    pts = max((i.engagement for i in c.items), default=0)
    engagement = min(math.log10(1 + pts) / 3, 1) * 15

    ages = [(now - i.published).total_seconds() / 3600 for i in c.items if i.published]
    freshness = (0.5 ** (min(ages) / 24)) * 15 if ages else 7

    ranks = [max(0, 1 - (i.rank - 1) / 30) for i in c.items if i.rank]
    rank_bonus = (sum(ranks) / len(ranks)) * 5 if ranks else 0

    return round(cross + engagement + freshness + rank_bonus, 1)

def already_posted(c: Cluster, posted_token_sets: list[set]) -> bool:
    toks = tokenize(c.title) | c.tokens
    for p in posted_token_sets:
        if p and len(toks & p) / len(toks | p) >= POSTED_SIMILARITY:
            return True
    return False


def rank_clusters(clusters, posted_token_sets):
    fresh = [c for c in clusters if not already_posted(c, posted_token_sets)]
    print(f"[Memory] {len(clusters) - len(fresh)} topics pehle post ho chuke, hata diye")
    return sorted(fresh, key=score_cluster, reverse=True)