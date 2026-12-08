import operator
from typing import TypedDict, Annotated, Optional


class TrendState(TypedDict, total=False):
    # select graph
    trends: list
    candidates: list
    assessed: list
    selected_topic: Optional[dict]
    # post graph
    research: list
    draft: str
    critique: dict
    revision_count: int
    guardrail_flags: list
    final_post: str
    approval: str            # approved / approved_edited / rejected
    errors: Annotated[list, operator.add]