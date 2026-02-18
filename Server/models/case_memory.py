from pydantic import BaseModel


class CaseMemory(BaseModel):
    problem: str
    resolution: str
    intent: str
    urgency: str