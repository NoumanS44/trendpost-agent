from langgraph.types import interrupt
from app.core.config import settings
from app.db import init_db, add_posted_topic, save_approved_post
from app.agent.state import TrendState


def approval_node(state: TrendState) -> dict:
    # NOTE: interrupt() se pehle koi side-effect nahi, kyunke resume par node dobara chalta hai
    decision = interrupt({
        "topic": state["selected_topic"]["title"],
        "post": state["final_post"],
        "score": state.get("critique", {}).get("score"),
        "flags": state.get("guardrail_flags", []),
        "drafts": state.get("revision_count"),
    })

    action = decision.get("action")
    if action == "edit" and decision.get("text", "").strip():
        print("[Approval] edited + approved")
        return {"final_post": decision["text"].strip(), "approval": "approved_edited"}
    if action == "approve":
        print("[Approval] approved")
        return {"approval": "approved"}
    print("[Approval] rejected")
    return {"approval": "rejected"}


def save_node(state: TrendState) -> dict:
    if not settings["content"].get("save_memory", True):
        print("[Save] save_memory=false, DB mein kuch save nahi hua")
        return {}

    init_db()
    topic = state["selected_topic"]
    approved = state["approval"].startswith("approved")
    add_posted_topic(topic["title"], set(topic["tokens"]),
                     status="approved" if approved else "rejected")
    if approved:
        save_approved_post(topic["title"], state["final_post"])
    print(f"[Save] topic memory updated ({'approved' if approved else 'rejected'})")
    return {}