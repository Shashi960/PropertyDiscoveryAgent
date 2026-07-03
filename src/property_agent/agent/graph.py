"""LangGraph ReAct-style agent graph."""

from __future__ import annotations

import json
import logging

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import tools_condition

from property_agent.agent.prompts import SYSTEM_PROMPT
from property_agent.agent.state import AgentState
from property_agent.agent.tool_node import LoggingToolNode
from property_agent.agent.tools_registry import get_agent_tools
from property_agent.config import settings
from property_agent.models.preferences import BuyerPreferences

logger = logging.getLogger("property_agent.agent")

_graph = None


def _build_graph():
    if not settings.groq_api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not set. Add it to .env before running the agent."
        )

    tools = get_agent_tools()
    llm = ChatOpenAI(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        base_url=settings.groq_base_url,
        temperature=0.2,
    )
    llm_with_tools = llm.bind_tools(tools)
    tool_node = LoggingToolNode(tools)

    def call_model(state: AgentState, *, preferences: BuyerPreferences) -> dict:
        preferences_json = json.dumps(
            preferences.model_dump(exclude_none=True),
            default=str,
        )
        system = SystemMessage(
            content=SYSTEM_PROMPT.format(preferences_json=preferences_json)
        )
        messages = [system, *state["messages"]]
        response = llm_with_tools.invoke(messages)
        if response.tool_calls:
            logger.info(
                "Agent selected tools: %s",
                [tc["name"] for tc in response.tool_calls],
            )
        return {"messages": [response]}

    workflow = StateGraph(AgentState)

    def agent_node(state: AgentState, config: RunnableConfig) -> dict:
        preferences = config.get("configurable", {}).get("preferences") or BuyerPreferences()
        return call_model(state, preferences=preferences)

    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tool_node.invoke)
    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
    workflow.add_edge("tools", "agent")

    return workflow.compile()


def get_graph():
    global _graph
    if _graph is None:
        _graph = _build_graph()
    return _graph


def reset_graph() -> None:
    """Clear cached graph (useful in tests)."""
    global _graph
    _graph = None
