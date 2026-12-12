import hashlib
import hmac
import httpx

from app.config import settings


async def send_text(phone: str, text: str) -> bool:
    if not settings.whatsapp_access_token or not settings.whatsapp_phone_number_id:
        return False
    url = f"https://graph.facebook.com/v21.0/{settings.whatsapp_phone_number_id}/messages"
    headers = {"Authorization": f"Bearer {settings.whatsapp_access_token}"}
    payload = {"messaging_product": "whatsapp", "to": phone, "type": "text", "text": {"body": text[:4096]}}
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(url, headers=headers, json=payload)
        return response.status_code < 300


def verify_signature(raw_body: bytes, signature: str | None) -> bool:
    if not settings.whatsapp_app_secret:
        return True
    if not signature or not signature.startswith("sha256="):
        return False
    expected = hmac.new(settings.whatsapp_app_secret.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(signature.removeprefix("sha256="), expected)
