from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class Trend(BaseModel):
    title: str
    url: str
    source: str                    # "hackernews", "reddit/technology", "rss/TechCrunch"
    engagement: int = 0            # HN points (Reddit/RSS mein 0)
    rank: int = 0                  # source mein position (1 = sabse upar)
    published: Optional[datetime] = None