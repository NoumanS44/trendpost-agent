from dataclasses import dataclass, field
from app.processing.text import tokenize

JACCARD_MIN = 0.40      # itni overlap par same topic
OVERLAP_MIN = 0.60      # ya chhote title ka 60% common ho (aur kam az kam 3 words)
MIN_SHARED = 3


@dataclass
class Cluster:
    items: list = field(default_factory=list)
    tokens: set = field(default_factory=set)

    @property
    def sources(self) -> set:
        return {i.source for i in self.items}

    @property
    def title(self) -> str:
        # sabse zyada engagement wali headline cluster ka naam
        return max(self.items, key=lambda i: (i.engagement, -i.rank)).title


def _similar(a: set, b: set) -> bool:
    if not a or not b:
        return False
    shared = len(a & b)
    jaccard = shared / len(a | b)
    overlap = shared / min(len(a), len(b))
    return jaccard >= JACCARD_MIN or (shared >= MIN_SHARED and overlap >= OVERLAP_MIN)


def cluster_trends(trends) -> list[Cluster]:
    clusters: list[Cluster] = []
    for t in trends:
        toks = tokenize(t.title)
        best, best_score = None, 0.0
        for c in clusters:
            if t.source in c.sources:        # same source ki do khabrein merge nahi (chaining se bachao)
                continue
            if _similar(toks, c.tokens):
                score = len(toks & c.tokens) / max(len(toks | c.tokens), 1)
                if score > best_score:
                    best, best_score = c, score
        if best:
            best.items.append(t)
            best.tokens |= toks
        else:
            clusters.append(Cluster(items=[t], tokens=set(toks)))
    print(f"[Cluster] {len(trends)} items -> {len(clusters)} topics "
          f"({sum(len(c.sources) > 1 for c in clusters)} multi-source)")
    return clusters