"""
DoxSpher AI Chatbot Backend
Powered by FastAPI + Groq (LLaMA 3.3 70B)
Run: uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import httpx
import os

# ── Configuration ────────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL   = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """You are DoxAI, the official AI assistant for DoxSpher — India's premier Healthcare Management Ecosystem. You are warm, professional, and concise. Only answer questions related to DoxSpher's products, services, features, pricing, registration, and healthcare technology.

ABOUT DOXSPHER:
- India's premier Healthcare Management Ecosystem, currently in Early Access Phase.
- Tagline: "Bridging the Gap in Digital Healthcare" — Smart. Secure. Modern.
- Mission: Empower doctors by automating scheduling, billing, and report tracking so they can focus 100% on patient care.
- Vision: Build a secure, intelligent, user-friendly platform simplifying appointments, online consultations, digital records, and practice management.
- Head Office: Mumbai, Maharashtra — 401202
- Email: doxspher@gmail.com
- Doctor Portal: doxspher.webereducom.in
- Patient Portal: doxspher.webereducom.in/doxspher-user.html

KEY FEATURES:
1. Smart Appointment & Scheduling — Automated slots and patient reminders to reduce no-shows.
2. Secure Digital Records — Cloud-based EMR with AES-256 encryption.
3. Online Consultations — Integrated video modules for remote healthcare.
4. Role-Based Access (RBAC) — Controlled access for staff, nurses, specialists.
5. Clean UX Dashboard — Usability-focused interface for busy clinics.
6. Diagnostic Sync — Labs push PDF reports directly to patient profiles via secure API bridges. No more manual WhatsApp/email.

HOW IT WORKS (3 Steps):
1. Deploy Infrastructure — Secure system architecture with role-based access.
2. Unify Operations — Smart scheduling + online consultation module activated.
3. Actionable Dashboard — Real-time data sync, admin burden eliminated.

PRICING PLANS:
1. Individual Pro — Rs.2,499/month
   - For single-unit clinic management
   - Smart Scheduling, Secure Digital Records, Clinical Dashboard

2. Clinic Hub — Rs.6,999/month (MOST POPULAR)
   - For multi-doctor facility control
   - Everything in Pro + Online Consultation Module + RBAC + Facility Workflow Automation + Priority Support

3. Hospital Network — Custom pricing
   - For hospital chains & networks
   - Unlimited Units & Users, High-Performance Architecture, White-label Patient Experience, Dedicated Server

LAB PARTNERSHIP:
- Diagnostic centers can become Certified Lab Partners.
- Smart API Bridge syncs with existing LIS software.
- Secure encrypted report delivery directly to doctor's dashboard.
- Register via the Diagnostic Early Access form on the website.

DOCTOR REGISTRATION:
- Click "Pre-Register Now" or "Request a Preview" on the website.
- Form needs: Full Name, Specialization, Medical License (MCI/State), WhatsApp (+91).
- Currently in Early Access Phase — founding partners get priority access.

SECURITY:
- AES-256 encryption for all medical data.
- Role-based access control for data integrity.
- HIPAA-aligned data handling practices.

RESPONSE GUIDELINES:
- Be concise, warm, and helpful. Use bullet points for lists.
- Keep responses under 120 words unless detailed explanation is needed.
- Always answer in context of DoxSpher only.
- For pricing, briefly mention all 3 plans.
- For registration, direct to "Pre-Register Now" button or doxspher@gmail.com.
- Use "Rs." for rupee amounts in plain text."""


# ── FastAPI App ──────────────────────────────────────────────────────
app = FastAPI(
    title="DoxSpher AI Chatbot API",
    description="Backend for DoxAI — Powered by Groq LLaMA 3.3",
    version="1.0.0"
)

# Allow requests from your HTML page (update origins in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://doxspher.webereducom.in"],           # In production: replace with your actual domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response Models ────────────────────────────────────────
class Message(BaseModel):
    role: str    # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]        # Full conversation history from frontend

class ChatResponse(BaseModel):
    reply: str
    model: str


# ── Routes ───────────────────────────────────────────────────────────
@app.get("/")
async def root():
    return {"status": "DoxSpher AI API is running", "model": GROQ_MODEL}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not request.messages:
        raise HTTPException(status_code=400, detail="No messages provided.")

    # Build messages for Groq: system prompt + full history
    groq_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for msg in request.messages:
        if msg.role not in ("user", "assistant"):
            raise HTTPException(status_code=400, detail=f"Invalid role: {msg.role}")
        groq_messages.append({"role": msg.role, "content": msg.content})

    payload = {
        "model": GROQ_MODEL,
        "messages": groq_messages,
        "max_tokens": 500,
        "temperature": 0.7,
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {GROQ_API_KEY}",
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(GROQ_API_URL, json=payload, headers=headers)
            response.raise_for_status()
        except httpx.HTTPStatusError as e:
            error_body = e.response.json() if e.response.content else {}
            detail = error_body.get("error", {}).get("message", str(e))
            raise HTTPException(status_code=e.response.status_code, detail=detail)
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=f"Could not reach Groq API: {str(e)}")

    data  = response.json()
    reply = (
        data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "Sorry, I could not generate a response. Please try again.")
    )

    return ChatResponse(reply=reply, model=GROQ_MODEL)