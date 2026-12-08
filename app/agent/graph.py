from langgraph.graph import StateGraph, START, END
from app.core.config import settings
from app.agent.state import TrendState
from app.agent.nodes import collect_node, rank_node, assess_node, select_node
from app.agent.content_nodes import (
    research_node, writer_node, review_node, finalize_node,
)
from app.agent.approval_nodes import approval_node, save_node

C = settings["content"]
# Sirf ye flags rewrite loop chalate hain; baaki human ko dikhte hain
HARD_FLAGS = ("Unsupported number", "Banned phrase", "Too long",
              "Too many hashtags", "Possible invented personal claim")


def route_after_rank(state: TrendState) -> str:
    return "has_topics" if state.get("candidates") else "empty"


def route_after_review(state: TrendState) -> str:
    score = state["critique"].get("score", 0)
    hard = [f for f in state.get("guardrail_flags", []) if f.startswith(HARD_FLAGS)]
    if score >= C["min_critic_score"] and not hard:
        return "done"
    if state.get("revision_count", 0) >= C["max_revisions"] + 1:
        return "done"          # limit poori: flags ke saath human ko dikhao
    return "revise"


def build_select_graph():
    b = StateGraph(TrendState)
    b.add_node("collect", collect_node)
    b.add_node("rank", rank_node)
    b.add_node("assess", assess_node)
    b.add_node("select", select_node)
    b.add_edge(START, "collect")
    b.add_edge("collect", "rank")
    b.add_conditional_edges("rank", route_after_rank,
                            {"has_topics": "assess", "empty": END})
    b.add_edge("assess", "select")
    b.add_edge("select", END)
    return b.compile()


def build_post_graph(checkpointer=None):
    b = StateGraph(TrendState)
    b.add_node("research", research_node)
    b.add_node("writer", writer_node)
    b.add_node("review", review_node)
    b.add_node("finalize", finalize_node)
    b.add_node("approval", approval_node)
    b.add_node("save", save_node)

    b.add_edge(START, "research")
    b.add_edge("research", "writer")
    b.add_edge("writer", "review")
    b.add_conditional_edges("review", route_after_review,
                            {"revise": "writer", "done": "finalize"})
    b.add_edge("finalize", "approval")
    b.add_edge("approval", "save")
    b.add_edge("save", END)
    return b.compile(checkpointer=checkpointer)