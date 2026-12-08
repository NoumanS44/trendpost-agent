from app.agent.graph import build_select_graph

result = build_select_graph().invoke({})

topic = result.get("selected_topic")
print("\n========== SELECTED TOPIC ==========")
if not topic:
    print("Koi topic select nahi hua.", result.get("errors", ""))
else:
    print("Title    :", topic["title"])
    print("Score    :", topic["final_score"], "| relevance:", topic["relevance"])
    print("Reason   :", topic["reason"])
    print("Sources  :", ", ".join(topic["sources"]))
    for l in topic["links"]:
        print(f"  - [{l['source']}] {l['url']}")
if result.get("errors"):
    print("\nErrors:", result["errors"])