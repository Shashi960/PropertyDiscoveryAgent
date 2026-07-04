"""FastAPI application serving the property discovery agent."""

from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from property_agent.agent.runner import chat
from property_agent.config import settings
from property_agent.models.chat import ChatRequest, ChatResponse

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)

app = FastAPI(
    title="Property Discovery Agent",
    description="Conversational AI agent for home-buying in Bengaluru",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest) -> ChatResponse:
    if not settings.groq_api_key:
        raise HTTPException(
            status_code=503,
            detail="GROQ_API_KEY is not configured on the server.",
        )
    try:
        return chat(request.session_id, request.message)
    except Exception as exc:
        logging.getLogger("property_agent.api").exception("Chat request failed")
        error_msg = str(exc)
        reply = "I encountered an error processing your request."
        if "429" in error_msg or "Rate limit" in error_msg:
            reply = "I am currently experiencing high demand and hit a rate limit. Please try again in a few moments."
        elif "Unknown locality" in error_msg:
            reply = "I currently support Bengaluru localities only. Please choose a supported locality."
        
        return ChatResponse(
            session_id=request.session_id,
            reply=reply,
            shortlist=[],
            clarifying_question=None,
            tool_calls_log=[]
        )
