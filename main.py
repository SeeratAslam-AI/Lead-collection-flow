"""
SafeX Solutions - WhatsApp Auto-Reply Bot
Module: Lead Collection Flow - FastAPI Server

Exposes:
    POST /webhook   -> Twilio WhatsApp webhook (receives incoming
                        WhatsApp messages, replies using TwiML)
    GET  /leads     -> view all collected leads (for demo / integration
                        with the group's dashboard module)
    POST /test-message -> simple JSON endpoint for testing without Twilio

Run with:
    uvicorn main:app --reload
"""

from fastapi import FastAPI, Form
from fastapi.responses import Response, JSONResponse
from pydantic import BaseModel

from lead_collection import handle_message
from database import init_db, save_lead, get_all_leads

app = FastAPI(title="SafeX Lead Collection Flow")

# Create the leads table on startup
init_db()


@app.post("/webhook")
async def whatsapp_webhook(From: str = Form(...), Body: str = Form(...)):
    """
    Twilio sends incoming WhatsApp messages as form-data with
    'From' (the sender's WhatsApp number) and 'Body' (message text).
    We reply using TwiML (XML) as required by Twilio.
    """
    reply_text = handle_message(user_id=From, message=Body, save_lead_callback=save_lead)

    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response><Message>{reply_text}</Message></Response>"""

    return Response(content=twiml, media_type="application/xml")


class TestMessage(BaseModel):
    user_id: str
    message: str


@app.post("/test-message")
async def test_message(payload: TestMessage):
    """
    Non-Twilio JSON endpoint for quick local testing, e.g. with:
    curl -X POST http://127.0.0.1:8000/test-message \
         -H "Content-Type: application/json" \
         -d '{"user_id": "923001234567", "message": "Hi"}'
    """
    reply = handle_message(
        user_id=payload.user_id,
        message=payload.message,
        save_lead_callback=save_lead,
    )
    return {"reply": reply}


@app.get("/leads")
async def leads():
    """Returns all collected leads as JSON (for dashboard/analytics module)."""
    return JSONResponse(content=get_all_leads())


@app.get("/")
async def root():
    return {"status": "Lead Collection Flow is running"}
