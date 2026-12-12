"""Endpoint HTTP untuk berinteraksi dengan graph."""
from fastapi import FastAPI, HTTPException
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field

from app.graph import MODEL, graph

app = FastAPI(title="Gemini LangGraph Agent")


class ChatRequest(BaseModel):
    pesan: str = Field(min_length=1, max_length=4000)
    thread_id: str = Field(default="default", max_length=64)


class ChatResponse(BaseModel):
    jawaban: str
    model: str


@app.get("/health")
def health() -> dict:
    """Dipakai HEALTHCHECK Docker dan orchestrator."""
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    """Proses satu giliran percakapan; thread_id menentukan memori percakapan."""
    try:
        hasil = graph.invoke(
            {"messages": [HumanMessage(content=req.pesan)]},
            config={"configurable": {"thread_id": req.thread_id}},
        )
    except Exception as exc:  # error upstream (kuota, key salah, jaringan)
        raise HTTPException(status_code=502, detail=f"Gagal memanggil LLM: {exc}") from exc
    return ChatResponse(jawaban=hasil["messages"][-1].text, model=MODEL)
