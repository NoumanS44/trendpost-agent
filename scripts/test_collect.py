from collections import Counter
from app.collectors import collect_all

trends = collect_all()

print("\nPer source:", dict(Counter(t.source for t in trends)))
print("\nSample (top HN):")
for t in [x for x in trends if x.source == "hackernews"][:5]:
    print(f"  [{t.engagement} pts] {t.title}\n     {t.url}")