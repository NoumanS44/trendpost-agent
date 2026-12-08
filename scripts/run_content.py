import uuid
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command
from app.agent.graph import build_select_graph, build_post_graph

sel = build_select_graph().invoke({})
topic = sel.get("selected_topic")
if not topic:
    raise SystemExit(f"Koi topic nahi mila. Errors: {sel.get('errors')}")
print("\nTOPIC:", topic["title"], f"(relevance {topic['relevance']})")

graph = build_post_graph(MemorySaver())
config = {"configurable": {"thread_id": f"test-{uuid.uuid4().hex[:6]}"}}
r = graph.invoke({"selected_topic": topic}, config)

while "__interrupt__" in r:
    p = r["__interrupt__"][0].value
    print("\n===== APPROVAL NEEDED =====")
    print(p["post"])
    print(f"\nScore: {p['score']} | drafts: {p['drafts']}")
    print("Flags:", p["flags"] or "none")
    a = input("\n(a)pprove / (e)dit / (r)eject: ").strip().lower()
    if a == "e":
        text = input("Naya poora text: ")
        resume = {"action": "edit", "text": text}
    else:
        resume = {"action": "approve" if a == "a" else "reject"}
    r = graph.invoke(Command(resume=resume), config)

print("\nFINAL:", r.get("approval"))