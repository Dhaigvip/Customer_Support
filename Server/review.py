from states import AgentState

def human_review(state: AgentState):
    # This node is intentionally interrupted before execution.
    # Return something meaningful so the UI knows why it paused.
    return {
        "review_request": {
            "reason": "High urgency support case requires human approval",
            "draft_answer": state.get("draft_answer"),
            "intent": state.get("intent"),
            "urgency": state.get("urgency"),
        }
    }