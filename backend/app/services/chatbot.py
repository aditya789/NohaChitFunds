import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.models import User


def load_available_chits():
    data_dir = Path(__file__).resolve().parent.parent.parent.parent / "data"
    results = []
    for filename in ("noha_chit_1.json", "noha_chit_2.json"):
        item = json.loads((data_dir / filename).read_text(encoding="utf-8"))
        results.append(item)
    return results


def build_reply(text: str, phone: str, db: Session) -> str:
    message = (text or "").strip().lower()
    if message in {"hi", "hello", "hey", "menu", "start"}:
        return ("Welcome to Noha Chit Funds (NCF)! Reply with:\n"
                "1 - Available chit funds\n"
                "2 - My chit details\n"
                "3 - Payment guidance\n"
                "4 - Help")
    if message in {"1", "funds", "available"}:
        chits = load_available_chits()
        lines = [f"{i}. {c['name']} ({c['code']}) - ₹{c['monthly_contribution']:,.0f}/month for {c['duration_months']} months"
                 for i, c in enumerate(chits, 1)]
        return "Available chit funds:\n" + "\n".join(lines)
    if message in {"2", "my", "details", "membership"}:
        user = db.query(User).filter(User.phone == phone).first()
        if not user:
            return "You are not registered yet. Reply with HELP or use the /auth/register API."
        return "Your available chit memberships:\n" + "\n".join(f"- Noha Chit {number}" for number in range(1, 7))
    if message in {"3", "payment", "pay"}:
        return "For payment status or a contribution link, contact the administrator and share your registered phone number and chit code."
    if message in {"4", "help"}:
        return "Send MENU for options, 1 for available chits, 2 for your memberships, or 3 for payment help."
    return "I didn't understand that. Send MENU to see available options."
