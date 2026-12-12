"""Definisi graph LangGraph dengan model Gemini."""
import os

from langchain_core.messages import SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph

# Nama model dibaca dari env agar bisa diganti tanpa rebuild image
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

SYSTEM_PROMPT = (
    "Kamu adalah asisten teknis yang ringkas dan akurat. "
    "Jawab dalam bahasa yang sama dengan pengguna."
)

# API key otomatis dibaca dari env GOOGLE_API_KEY
llm = ChatGoogleGenerativeAI(model=MODEL, temperature=0.3, max_retries=2)


def node_jawab(state: MessagesState) -> dict:
    """Kirim seluruh riwayat percakapan ke Gemini dan tambahkan balasannya ke state."""
    pesan = [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]
    return {"messages": [llm.invoke(pesan)]}


def bangun_graph():
    """Bangun dan compile graph: START -> jawab -> END, dengan memori per thread."""
    builder = StateGraph(MessagesState)
    builder.add_node("jawab", node_jawab)
    builder.add_edge(START, "jawab")
    builder.add_edge("jawab", END)
    # MemorySaver menyimpan riwayat di RAM proses (hilang saat container restart)
    return builder.compile(checkpointer=MemorySaver())


graph = bangun_graph()
