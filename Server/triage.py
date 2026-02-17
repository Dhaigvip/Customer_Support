from langchain_core.messages import SystemMessage, HumanMessage
import pydantic
from llm import llm
from states import AgentState

from pydantic import BaseModel


class TriageResult(BaseModel):
    intent: str
    urgency: str  # low | medium | high


from langchain_core.messages import SystemMessage, HumanMessage
from llm import llm


async def triage(state: AgentState):

    structured_llm = llm.with_structured_output(TriageResult)

    prompt = """
Classify the customer support request.

Rules:
- payment problems or charged but failed => high urgency
- login/account access => medium
- general questions => low

Return only the fields.
"""

    result: TriageResult = await structured_llm.ainvoke(
        [SystemMessage(content=prompt), HumanMessage(content=state["query"])]
    )

    return {"intent": result.intent, "urgency": result.urgency}
