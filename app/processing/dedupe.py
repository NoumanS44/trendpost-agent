from app.processing.text import normalize_url, tokenize


def dedupe(trends):
    """Same URL ya same title ho to ek rakho (jis ki engagement zyada ho)."""
    best = {}
    for t in trends:
        try:
            keys = (normalize_url(t.url), " ".join(sorted(tokenize(t.title))))
        except Exception:
            continue
        existing = next((best[k] for k in keys if k in best), None)
        if existing is None or t.engagement > existing.engagement:
            for k in keys:
                best[k] = t
    unique = {id(v): v for v in best.values()}
    result = list(unique.values())
    print(f"[Dedupe] {len(trends)} -> {len(result)}")
    return result