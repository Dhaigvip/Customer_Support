from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from states import AgentState
from triage import triage
from draft import draft_answer
from review import human_review
from finalize import finalize

builder = StateGraph(AgentState)

builder.add_node("triage", triage)
builder.add_node("draft", draft_answer)
builder.add_node("review", human_review)
builder.add_node("finalize", finalize)

builder.add_edge(START, "triage")
builder.add_edge("triage", "draft")

def route_after_draft(state: AgentState):
    if state["requires_human"]:
        return "review"
    return "finalize"

builder.add_conditional_edges("draft", route_after_draft, ["review", "finalize"])

builder.add_edge("review", "finalize")
builder.add_edge("finalize", END)

memory = MemorySaver()

support_graph = builder.compile(
    checkpointer=memory,
    interrupt_before=["review"]
)