"""Logging tool executor node for the LangGraph agent."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

from langchain_core.messages import AIMessage, ToolMessage
from langgraph.prebuilt import ToolNode

from property_agent.agent.state import AgentState
from property_agent.models.ranking import RankedProperty

logger = logging.getLogger("property_agent.agent")


class LoggingToolNode:
    """Execute tool calls with console logging and structured audit trail."""

    def __init__(self, tools: list) -> None:
        self._tool_node = ToolNode(tools, handle_tool_errors=True)
        self._tools_by_name = {tool.name: tool for tool in tools}

    def invoke(self, state: AgentState) -> dict:
        last_message = state["messages"][-1]
        if not isinstance(last_message, AIMessage) or not last_message.tool_calls:
            return {"messages": []}

        for tool_call in last_message.tool_calls:
            logger.info(
                "TOOL CALL → %s | args=%s",
                tool_call["name"],
                json.dumps(tool_call["args"], default=str),
            )

        result = self._tool_node.invoke(state)

        logs: list[dict] = []
        shortlist = list(state.get("shortlist", []))
        tool_messages: list[ToolMessage] = result.get("messages", [])

        for tool_call, tool_message in zip(last_message.tool_calls, tool_messages):
            summary = _summarize_result(tool_message.content)
            logger.info(
                "TOOL RESULT ← %s | summary=%s",
                tool_call["name"],
                summary,
            )
            logs.append(
                {
                    "tool_name": tool_call["name"],
                    "arguments": tool_call["args"],
                    "result_summary": summary,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "property_ids": (
                        _parse_property_ids(tool_message.content)
                        if tool_call["name"] == "search_properties"
                        else None
                    ),
                }
            )

            if tool_call["name"] == "rank_properties":
                shortlist = _parse_ranked_properties(tool_message.content)

            if tool_call["name"] == "search_properties":
                ids = _parse_property_ids(tool_message.content)
                if ids:
                    logger.info("Candidates found: %d properties", len(ids))

        return {
            "messages": tool_messages,
            "tool_calls_log": logs,
            "shortlist": shortlist,
        }


def _summarize_result(content: str | list, max_len: int = 240) -> str:
    text = content if isinstance(content, str) else json.dumps(content, default=str)
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."


def _parse_ranked_properties(content: str | list) -> list[dict]:
    try:
        raw = json.loads(content) if isinstance(content, str) else content
        if not isinstance(raw, list):
            return []
        ranked = [RankedProperty.model_validate(item) for item in raw]
        return [item.model_dump() for item in ranked]
    except (json.JSONDecodeError, ValueError):
        return []


def _parse_property_ids(content: str | list) -> list[str]:
    try:
        raw = json.loads(content) if isinstance(content, str) else content
        if not isinstance(raw, list):
            return []
        return [item["id"] for item in raw if isinstance(item, dict) and "id" in item]
    except json.JSONDecodeError:
        return []
