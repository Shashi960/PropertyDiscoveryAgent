"""Streamlit chat UI for the Property Discovery Agent."""

from __future__ import annotations

import json
import os
import uuid
from pathlib import Path

import httpx
import streamlit as st
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DEFAULT_API_URL = os.getenv("STREAMLIT_API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Property Discovery Agent",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .property-card {
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 0.75rem;
        background: #fafafa;
    }
    .score-badge {
        font-weight: 600;
        color: #1f77b4;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_session_state() -> None:
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "api_url" not in st.session_state or st.session_state.api_url == "http://localhost:8000":
        st.session_state.api_url = DEFAULT_API_URL


def reset_conversation() -> None:
    st.session_state.session_id = str(uuid.uuid4())
    st.session_state.messages = []


def call_chat_api(message: str) -> dict:
    url = f"{st.session_state.api_url.rstrip('/')}/chat"
    payload = {"session_id": st.session_state.session_id, "message": message}
    with httpx.Client(timeout=120.0) as client:
        response = client.post(url, json=payload)
        response.raise_for_status()
        return response.json()


def render_score_breakdown(breakdown: dict) -> None:
    cols = st.columns(4)
    items = list(breakdown.items())
    for idx, (label, value) in enumerate(items):
        cols[idx % 4].metric(label.replace("_", " ").title(), f"{value:.0f}")


def render_shortlist(shortlist: list[dict]) -> None:
    if not shortlist:
        return

    st.markdown("### 🏘️ Ranked shortlist")
    for rank, item in enumerate(shortlist, start=1):
        prop = item.get("property", {})
        score = item.get("overall_score", 0)
        with st.container():
            st.markdown(
                f"**#{rank} {prop.get('name', 'Unknown')}** (`{prop.get('id', '')}`) "
                f"— **{prop.get('price_lakhs', '?')}L** · "
                f"{prop.get('bedrooms', '?')}BHK · **{prop.get('locality', '')}** "
                f"· Score: **{score:.1f}/100**"
            )
            if item.get("commute_minutes") is not None:
                st.caption(f"Commute: ~{item['commute_minutes']} min")

            col_pros, col_cons = st.columns(2)
            with col_pros:
                st.markdown("**Pros**")
                for pro in item.get("pros", []):
                    st.markdown(f"- {pro}")
            with col_cons:
                st.markdown("**Cons**")
                for con in item.get("cons", []):
                    st.markdown(f"- {con}")

            st.info(item.get("reason", ""))

            with st.expander("Score breakdown"):
                render_score_breakdown(item.get("score_breakdown", {}))

            st.divider()


def render_tool_calls(tool_calls_log: list[dict]) -> None:
    if not tool_calls_log:
        st.caption("No tools were called this turn.")
        return

    st.markdown("### 🔧 Tool calls (agent autonomy log)")
    for idx, entry in enumerate(tool_calls_log, start=1):
        tool_name = entry.get("tool_name", "unknown")
        with st.expander(f"{idx}. `{tool_name}` — {entry.get('timestamp', '')[:19]}"):
            st.markdown("**Arguments**")
            st.code(json.dumps(entry.get("arguments", {}), indent=2), language="json")
            st.markdown("**Result summary**")
            st.text(entry.get("result_summary", ""))
            if entry.get("property_ids"):
                st.markdown(f"**Property IDs returned:** {len(entry['property_ids'])}")


def render_sidebar() -> None:
    with st.sidebar:
        st.header("Settings")
        st.session_state.api_url = st.text_input(
            "API URL",
            value=st.session_state.api_url,
            help="FastAPI backend base URL",
        )

        st.text_input("Session ID", value=st.session_state.session_id, disabled=True)

        if st.button("New conversation", use_container_width=True):
            reset_conversation()
            st.rerun()

        st.divider()
        st.markdown("**Try asking:**")
        st.markdown(
            "- *3BHK under 80L near a good school, quiet locality, "
            "short commute to Whitefield*\n"
            "- *Actually make it 4BHK*\n"
            "- *Drop ones far from a metro station*"
        )

        st.divider()
        st.caption("Listing, neighbourhood & commute data is mocked. "
                   "Tool selection & reasoning use Groq (Llama 3.3 70B) live.")


def main() -> None:
    init_session_state()
    render_sidebar()

    st.title("🏠 Property Discovery Agent")
    st.caption(
        "Conversational home-buying assistant for Bengaluru — "
        "the LLM autonomously chooses tools each turn."
    )

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant":
                if msg.get("shortlist"):
                    render_shortlist(msg["shortlist"])
                if st.session_state.get("show_tools", True) and msg.get("tool_calls_log"):
                    with st.expander("Tool calls this turn", expanded=False):
                        render_tool_calls(msg["tool_calls_log"])

    if prompt := st.chat_input("Describe your ideal home in Bengaluru..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Agent is reasoning and selecting tools..."):
                try:
                    data = call_chat_api(prompt)
                except httpx.ConnectError:
                    st.error(
                        f"Cannot reach API at `{st.session_state.api_url}`. "
                        "Start the backend: `uvicorn property_agent.main:app --reload --port 8000`"
                    )
                    st.session_state.messages.pop()
                    return
                except httpx.HTTPStatusError as exc:
                    detail = exc.response.text
                    try:
                        detail = exc.response.json().get("detail", detail)
                    except Exception:
                        pass
                    st.error(f"API error ({exc.response.status_code}): {detail}")
                    st.session_state.messages.pop()
                    return
                except Exception as exc:
                    st.error(f"Unexpected error: {exc}")
                    st.session_state.messages.pop()
                    return

            reply = data.get("reply", "")
            st.markdown(reply)

            shortlist = data.get("shortlist", [])
            tool_calls_log = data.get("tool_calls_log", [])

            if data.get("clarifying_question"):
                st.warning(data["clarifying_question"])

            render_shortlist(shortlist)

            if tool_calls_log:
                with st.expander("Tool calls this turn", expanded=True):
                    render_tool_calls(tool_calls_log)

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": reply,
                    "shortlist": shortlist,
                    "tool_calls_log": tool_calls_log,
                }
            )


if __name__ == "__main__":
    main()
