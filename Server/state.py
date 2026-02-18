from typing import TypedDict, List, Optional
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from typing import Annotated


class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]

    query: str
    intent: Optional[str]
    urgency: Optional[str]
    
    kb_docs: List[dict]
    case_memories: List[dict]
    context: Optional[str]

    draft_answer: Optional[str]
    final_answer: Optional[str]

    requires_human: bool
    human_feedback: Optional[str]
