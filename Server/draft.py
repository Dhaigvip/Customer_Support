from langchain_core.messages import SystemMessage, HumanMessage
from llm import llm
from states import AgentState


async def draft_answer(state: AgentState):

    prompt = f"""
You are a customer support agent.

Intent: {state['intent']}
Urgency: {state['urgency']}

Write a helpful answer.
If billing related, be careful and conservative.
"""

    response = await llm.ainvoke(
        [SystemMessage(content=prompt), HumanMessage(content=state["query"])]
    )

    requires_human = state["urgency"] == "high"

    return {"draft_answer": response.content, "requires_human": requires_human}
