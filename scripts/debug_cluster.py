from app.collectors import collect_all
from app.processing.dedupe import dedupe
from app.processing.cluster import cluster_trends

clusters = cluster_trends(dedupe(collect_all()))
print("\n===== MULTI-SOURCE CLUSTERS =====")
for c in clusters:
    if len(c.sources) > 1:
        for i in c.items:
            print(f"  [{i.source}] {i.title}")
        print()

print("===== AI/Amazon related (check ke liye) =====")
for c in clusters:
    for i in c.items:
        if any(k in i.title.lower() for k in ("amazon", "ergo", "nvidia", "openai", "gemma")):
            print(f"  [{i.source}] {i.title}")