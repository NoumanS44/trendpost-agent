import re
from app.core.config import settings

C = settings["content"]

PERSONAL_PATTERNS = [
    r"\bI (built|launched|posted|started|founded|led|wrote|learned|spent)\b",
    r"\bmy (team|company|startup|clients?|boss)\b",
    r"\b(months?|years?) ago,? I\b",
    r"\bI've (read|built|spent|worked)\b",
]


def check_post(draft: str, research_text: str) -> list[str]:
    """Pure code checks. Khali list = sab theek."""
    flags = []
    tags = re.findall(r"#\w+", draft)
    body = re.sub(r"#\w+", "", draft)
    low = draft.lower()

    if len(draft) > C["max_chars"]:
        flags.append(f"Too long: {len(draft)} chars (max {C['max_chars']}). Shorten it.")

    if len(tags) > C["max_hashtags"]:
        flags.append(f"Too many hashtags: {len(tags)} (max {C['max_hashtags']}).")

    for phrase in C["banned_phrases"]:
        if phrase.lower() in low:
            flags.append(f"Banned phrase used: '{phrase}'. Rephrase naturally.")

    # Fake stats rokna: har number research mein hona chahiye
    research_low = research_text.lower()
    for n in set(re.findall(r"\d+(?:[.,]\d+)*%?", body)):
        n_clean = n.rstrip(".,")
        if n_clean and n_clean.lower() not in research_low:
            flags.append(f"Unsupported number '{n_clean}' (not in research). Remove it.")

    # Fake personal story rokna
    for pat in PERSONAL_PATTERNS:
        if re.search(pat, body, flags=re.IGNORECASE):
            flags.append("Possible invented personal claim. Remove or rewrite as commentary.")
            break

    return flags