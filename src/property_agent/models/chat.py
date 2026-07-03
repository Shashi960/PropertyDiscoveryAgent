from pydantic import BaseModel, Field

from .ranking import RankedProperty


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    shortlist: list[RankedProperty] = Field(default_factory=list)
    clarifying_question: str | None = None
    tool_calls_log: list[dict] = Field(default_factory=list)
