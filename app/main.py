from __future__ import annotations
import os
import traceback
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import requests

from .memory import MemoryStore
from .providers import EchoProvider, OpenAIProvider, OllamaProvider

load_dotenv()

app = FastAPI(title="My Chatbot")

# ----- CORS -----
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*", "http://localhost:3000", "http://127.0.0.1:5500"],  # Add your front-end URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----- Serve static files (frontend) -----
static_dir = os.path.join(os.path.dirname(__file__), "..", "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# ----- Request Models -----
class ChatRequest(BaseModel):
    message: str
    session_id: str

class ClearRequest(BaseModel):
    session_id: str

# ----- Memory Store -----
memory = MemoryStore()

# ----- Provider Helpers -----
def get_provider_name() -> str:
    return os.getenv("PROVIDER", "echo").lower()

def get_provider():
    provider = get_provider_name()
    if provider == "openai":
        return OpenAIProvider()
    if provider == "ollama":
        return OllamaProvider()
    return EchoProvider()

# ----- Routes -----
@app.get("/")
def root():
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return JSONResponse({"error": "index.html not found"}, status_code=404)

@app.post("/api/chat")
def chat(req: ChatRequest):
    provider = get_provider()
    history = memory.get_history(req.session_id)

    # Append user message
    memory.append(req.session_id, "user", req.message)

    # Generate reply safely
    try:
        reply = provider.generate(history=history, user_message=req.message)
    except requests.exceptions.RequestException as e:
        print("Provider connection error:", e)
        traceback.print_exc()
        reply = "Provider connection error. Please check the provider server."
    except Exception as e:
        print("Provider error:", e)
        traceback.print_exc()
        reply = f"Provider error: {e}"

    # Append assistant reply
    memory.append(req.session_id, "assistant", reply)

    return JSONResponse({"reply": reply})

@app.post("/api/clear")
def clear(req: ClearRequest):
    try:
        memory.clear(req.session_id)
        return JSONResponse({"ok": True})
    except Exception as e:
        print("Error clearing session:", e)
        traceback.print_exc()
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)
