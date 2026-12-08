import hashlib
import re
from urllib.parse import urlparse, parse_qsl, urlencode

STOPWORDS = set("""a an the and or but of to in on for with at by from as is are was were be been
this that these those it its into over after before about how why what who when new says say
will can could would should has have had not no more than just up out your you we our their
vs via using use get gets got now first latest report reports""".split())

TRACKING = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "ref", "source"}


def normalize_url(url: str) -> str:
    p = urlparse(url.strip())
    host = p.netloc.lower().removeprefix("www.")
    query = urlencode([(k, v) for k, v in parse_qsl(p.query) if k.lower() not in TRACKING])
    path = p.path.rstrip("/")
    return f"{host}{path}" + (f"?{query}" if query else "")


def url_hash(url: str) -> str:
    return hashlib.sha1(normalize_url(url).encode()).hexdigest()


def tokenize(title: str) -> set:
    words = re.findall(r"[a-z0-9][a-z0-9.\-]*", title.lower())
    return {w.strip(".-") for w in words if len(w) > 1 and w not in STOPWORDS}