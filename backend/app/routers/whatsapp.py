from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.services.chatbot import build_reply
from app.services.whatsapp import send_text, verify_signature

router = APIRouter(prefix="/whatsapp", tags=["whatsapp"])


@router.get("/webhook")
def verify_webhook(hub_mode: str, hub_verify_token: str, hub_challenge: str):
    if hub_mode == "subscribe" and hub_verify_token == settings.whatsapp_verify_token:
        return int(hub_challenge)
    raise HTTPException(403, "Webhook verification failed")


@router.post("/webhook")
async def whatsapp_webhook(request: Request, db: Session = Depends(get_db), x_hub_signature_256: str | None = Header(None)):
    raw_body = await request.body()
    if not verify_signature(raw_body, x_hub_signature_256):
        raise HTTPException(403, "Invalid webhook signature")
    payload = await request.json()

    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            for message in value.get("messages", []):
                phone = message.get("from")
                text = message.get("text", {}).get("body", "")
                if phone:
                    reply = build_reply(text, phone, db)
                    await send_text(phone, reply)
    return {"status": "ok"}
