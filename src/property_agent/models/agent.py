from pydantic import BaseModel, Field

from .preferences import BuyerPreferences


class ToolCallRecord(BaseModel):
    tool_name: str
    arguments: dict
    result_summary: str
    timestamp: str


class AgentSessionState(BaseModel):
    session_id: str
    preferences: BuyerPreferences = Field(default_factory=BuyerPreferences)
    candidate_property_ids: list[str] = Field(default_factory=list)
    last_shortlist: list[str] = Field(default_factory=list)
    tool_call_history: list[ToolCallRecord] = Field(default_factory=list)
    message_history: list[dict] = Field(default_factory=list)
