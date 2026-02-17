from states import AgentState


async def finalize(state: AgentState):

    if state.get("human_feedback"):
        return {"final_answer": state["human_feedback"]}

    return {"final_answer": state["draft_answer"]}