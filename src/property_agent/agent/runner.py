"""Invoke the LangGraph agent for a chat session."""

from __future__ import annotations

import logging

from langchain_core.messages import AIMessage, HumanMessage, messages_from_dict, messages_to_dict
from langchain_core.runnables import RunnableConfig

from property_agent.agent.graph import get_graph
from property_agent.data.session_store import get_session, save_session
from property_agent.models.agent import ToolCallRecord
from property_agent.models.chat import ChatResponse
from property_agent.models.preferences import BuyerPreferences
from property_agent.models.ranking import RankedProperty

logger = logging.getLogger("property_agent.agent")


def extract_reply(messages: list) -> str:
    for message in reversed(messages):
        if isinstance(message, AIMessage) and message.content:
            if isinstance(message.content, str):
                return message.content
            if isinstance(message.content, list):
                text_parts = [
                    block.get("text", "")
                    for block in message.content
                    if isinstance(block, dict) and block.get("type") == "text"
                ]
                if text_parts:
                    return "\n".join(text_parts)
    return "I couldn't generate a response. Please try again."


def merge_preferences(current: BuyerPreferences, tool_logs: list[dict]) -> BuyerPreferences:
    data = current.model_dump()
    for entry in tool_logs:
        args = entry.get("arguments", {})
        if entry["tool_name"] == "search_properties":
            if args.get("max_price_lakhs") is not None:
                data["budget_max_lakhs"] = args["max_price_lakhs"]
            if args.get("min_price_lakhs") is not None:
                data["budget_min_lakhs"] = args["min_price_lakhs"]
            if args.get("min_bedrooms") is not None:
                data["bedrooms"] = args["min_bedrooms"]
            if args.get("locality"):
                localities = set(data.get("preferred_localities") or [])
                localities.add(args["locality"])
                data["preferred_localities"] = sorted(localities)
        if entry["tool_name"] == "rank_properties":
            if args.get("budget_max_lakhs") is not None:
                data["budget_max_lakhs"] = args["budget_max_lakhs"]
            if args.get("budget_min_lakhs") is not None:
                data["budget_min_lakhs"] = args["budget_min_lakhs"]
            if args.get("target_bedrooms") is not None:
                data["bedrooms"] = args["target_bedrooms"]
            if args.get("commute_destination"):
                data["commute_destination"] = args["commute_destination"]
            if args.get("max_commute_minutes") is not None:
                data["max_commute_minutes"] = args["max_commute_minutes"]
    return BuyerPreferences.model_validate(data)


def update_session_candidates(session, tool_logs: list[dict], shortlist: list[dict]) -> None:
    for entry in tool_logs:
        if entry["tool_name"] == "search_properties":
            ids = entry.get("property_ids")
            if ids:
                session.candidate_property_ids = ids

    if shortlist:
        session.last_shortlist = [
            item["property"]["id"]
            for item in shortlist
            if isinstance(item, dict) and "property" in item
        ]


def chat(session_id: str, message: str) -> ChatResponse:
    """Run one conversational turn: load history, invoke agent, persist state."""
    session = get_session(session_id)
    history = [messages_from_dict([m])[0] for m in session.message_history]
    history.append(HumanMessage(content=message))

    graph = get_graph()
    initial_state = {
        "messages": history,
        "tool_calls_log": [],
        "shortlist": [],
    }

    logger.info("Session %s — user message: %s", session_id, message)

    result = graph.invoke(
        initial_state,
        config=RunnableConfig(
            configurable={"preferences": session.preferences},
            recursion_limit=12,
        ),
    )

    all_messages = result["messages"]
    turn_logs = result.get("tool_calls_log", [])
    shortlist_raw = result.get("shortlist", [])

    session.message_history = messages_to_dict(
        [m for m in all_messages if m.type in {"human", "ai", "tool"}]
    )
    session.preferences = merge_preferences(session.preferences, turn_logs)
    session.tool_call_history.extend(
        ToolCallRecord.model_validate(
            {k: v for k, v in entry.items() if k in ToolCallRecord.model_fields}
        )
        for entry in turn_logs
    )
    update_session_candidates(session, turn_logs, shortlist_raw)
    save_session(session)

    reply = extract_reply(all_messages)
    shortlist = [RankedProperty.model_validate(item) for item in shortlist_raw]

    clarifying_question = None
    if not shortlist and not turn_logs and reply.strip().endswith("?"):
        clarifying_question = reply

    return ChatResponse(
        session_id=session_id,
        reply=reply,
        shortlist=shortlist,
        clarifying_question=clarifying_question,
        tool_calls_log=turn_logs,
    )
