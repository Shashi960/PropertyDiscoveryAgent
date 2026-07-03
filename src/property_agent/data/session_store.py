"""In-memory session store for conversation and agent state."""

from property_agent.models.agent import AgentSessionState

_sessions: dict[str, AgentSessionState] = {}


def get_session(session_id: str) -> AgentSessionState:
    if session_id not in _sessions:
        _sessions[session_id] = AgentSessionState(session_id=session_id)
    return _sessions[session_id]


def save_session(session: AgentSessionState) -> None:
    _sessions[session.session_id] = session


def clear_sessions() -> None:
    _sessions.clear()
