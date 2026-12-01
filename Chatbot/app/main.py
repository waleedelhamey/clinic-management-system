from pathlib import Path
from fastapi import BackgroundTasks, Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.booking import send_webhook
from app.llm import chat
from app.tenants import get_tenant_by_key, load_all

app = FastAPI(title="Multi-Business Chatbot API")

# Get the absolute path to the static folder
BASE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

# Dynamically allow all origins for now (we validate via API Key anyway)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    history: list[dict] = []
    lang: str = "fr"

def current_tenant(x_api_key: str = Header(...)):
    tenant = get_tenant_by_key(x_api_key)
    if not tenant:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return tenant

@app.post("/v1/chat")
def chat_endpoint(body: ChatRequest, background: BackgroundTasks, tenant=Depends(current_tenant)):
    try:
        reply, booking = chat(tenant, body.message, body.history, body.lang)
    except Exception as e:
        print("LLM error:", e)
        raise HTTPException(status_code=503, detail="Assistant temporarily unavailable")

    if booking:
        background.add_task(send_webhook, tenant, "booking.created", booking)

    return {"reply": reply, "booking_created": booking is not None}

@app.get("/health")
def health():
    return {"status": "ok", "active_businesses": len(load_all())}