from app.db import init_db, save_raw_trends, get_posted_tokens
from app.collectors import collect_all
from app.processing.text import url_hash
from app.processing.dedupe import dedupe
from app.processing.cluster import cluster_trends
from app.processing.scoring import rank_clusters, score_cluster

init_db()
trends = collect_all()
if not trends:
    raise SystemExit("Koi trend nahi mila, run roka")

new = save_raw_trends(trends, url_hash)        # pehle raw data safe
print(f"[DB] {new} naye items save (baaki pehle se maujood)")

clusters = cluster_trends(dedupe(trends))
ranked = rank_clusters(clusters, get_posted_tokens())

print("\n===== TOP 10 TOPICS =====")
for i, c in enumerate(ranked[:10], 1):
    print(f"{i}. [{score_cluster(c)}] {c.title}")
    print(f"   sources ({len(c.sources)}): {', '.join(sorted(c.sources))}")