from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from state import AgentState
from nodes.triage import triage
from nodes.retrieve_kb import retrieve_kb
from nodes.retrieve_cases import retrieve_cases
from nodes.assemble_context import assemble_context
from nodes.draft import draft_answer
from nodes.review import human_review
from nodes.finalize import finalize

from nodes.save_case_memory import save_case_memory

builder = StateGraph(AgentState)

builder.add_node("triage", triage)

builder.add_node("retrieve_kb", retrieve_kb)
builder.add_node("retrieve_cases", retrieve_cases)

builder.add_node("assemble_context", assemble_context)
builder.add_node("draft", draft_answer)
builder.add_node("review", human_review)
builder.add_node("finalize", finalize)
builder.add_node("save_case_memory", save_case_memory)

builder.add_edge(START, "triage")

# Fan out in parallel
builder.add_edge("triage", "retrieve_kb")
builder.add_edge("triage", "retrieve_cases")

# Fan in to merge
builder.add_edge("retrieve_kb", "assemble_context")
builder.add_edge("retrieve_cases", "assemble_context")

builder.add_edge("assemble_context", "draft")


def route_after_draft(state: AgentState):
    if state.get("requires_human"):
        return "review"
    return "finalize"


builder.add_conditional_edges("draft", route_after_draft, ["review", "finalize"])
builder.add_edge("review", "finalize")
builder.add_edge("finalize", "save_case_memory")
builder.add_edge("save_case_memory", END)

memory = MemorySaver()
support_graph = builder.compile(checkpointer=memory, interrupt_before=["review"])
