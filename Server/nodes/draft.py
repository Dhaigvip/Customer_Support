from langchain_core.messages import SystemMessage, HumanMessage
from llm import llm
from state import AgentState


async def draft_answer(state: AgentState):
    prompt = f"""
You are a customer support agent.

Intent: {state['intent']}
Urgency: {state['urgency']}

Use the context below (KB + past cases) to answer accurately.
If context does not contain the answer, say what info is missing.

CONTEXT:
{state.get("context","")}
"""

    response = await llm.ainvoke(
        [SystemMessage(content=prompt), HumanMessage(content=state["query"])]
    )

    requires_human = state["urgency"] == "high"
    return {"draft_answer": response.content, "requires_human": requires_human}
