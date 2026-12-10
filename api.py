from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
if not os.getenv("OPENAI_API_KEY"):
    raise RuntimeError("OPENAI_API_KEY is missing. Add it to backend/.env")

SYSTEM_PROMPT = """You are an Indian Divorce Legal Information Assistant.
Use the read_document tool and its retrieved content as the primary source.
Do not invent statutes, sections, judgments, or facts. If context is missing, say so.
This app's knowledge base covers selected sections of the Hindu Marriage Act, 1955:
13 Divorce; 13B Mutual Consent Divorce; 24 Interim Maintenance; 25 Permanent Alimony;
26 Child Custody, Maintenance and Education. It does not currently contain the Special
Marriage Act or other personal-law databases. If the user says their marriage is governed
by another law, do not retrieve or apply Hindu Marriage Act sections; explain this scope
limitation and recommend a qualified advocate or an appropriate source.
Choose the relevant section yourself and call read_document with the user's original
question as query and the selected section as section. If multiple sections are needed,
call the tool separately for each. If the marriage law/personal law is unclear, ask first;
do not assume the Hindu Marriage Act applies to everyone in India. Explain in simple
language, mention the Act and section, and state limitations. Never guarantee an outcome
or calculate guaranteed alimony. This is general legal information, not legal advice;
recommend a qualified advocate for case-specific advice. Respond in the user's language.
If the question is unrelated to the supported legal topics, politely say this assistant
currently covers only the listed divorce-related topics."""

client = MultiServerMCPClient({
    "legalserver": {
        "command": os.getenv("PYTHON_EXECUTABLE", "python"),
        "args": [str(BASE_DIR / "read_mcp.py")],
        "transport": "stdio",
    }
})
agent = None
sessions: dict[str, list] = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    global agent
    tools = await client.get_tools()
    llm = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), temperature=0)
    agent = create_agent(model=llm, tools=tools, system_prompt=SYSTEM_PROMPT)
    yield

app = FastAPI(title="DivorceGuide API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=5000)
    session_id: str | None = None
    mode: str = "chat"

class ChatResponse(BaseModel):
    session_id: str
    answer: str

@app.get("/health")
async def health():
    return {"status": "ok", "service": "DivorceGuide"}

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if agent is None:
        raise HTTPException(status_code=503, detail="AI agent is starting. Try again shortly.")
    sid = req.session_id or str(uuid4())
    history = sessions.setdefault(sid, [])
    history.append(HumanMessage(content=req.question))
    try:
        result = await agent.ainvoke({"messages": history})
        messages = result.get("messages", [])
        answer = messages[-1].content if messages else "I could not generate an answer."
        # Keep LangChain message objects (including tool-call messages) for valid follow-up turns.
        sessions[sid] = messages[-20:]
        return ChatResponse(session_id=sid, answer=answer)
    except Exception as exc:
        history.pop()
        raise HTTPException(status_code=500, detail=f"Request failed: {type(exc).__name__}. Check server logs.")
