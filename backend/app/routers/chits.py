import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    ChitMemberPermission,
    NohaChit1,
    NohaChit2,
    NohaChit3,
    NohaChit4,
    NohaChit5,
    NohaChit6,
    User,
)
from app.schemas import ChitOut, ChitPermissionOut, ChitPermissionUpdate, ChitScheduleOut, ChitScheduleUpdate, ChitUpdate
from app.security import decode_access_token

router = APIRouter(prefix="/chits", tags=["chits"])
bearer_optional = HTTPBearer(auto_error=False)
DATA_DIR = Path(__file__).resolve().parent.parent.parent / ".." / "data"


def load_chit_metadata():
    files = {number: DATA_DIR / f"noha_chit_{number}.json" for number in range(1, 7)}
    return [json.loads(files[number].read_text(encoding="utf-8")) for number in range(1, 7)]


def to_chit_out(chit_id: int, item: dict) -> dict:
    return {
        "id": chit_id,
        "name": item["name"],
        "code": item["code"],
        "total_value": item["total_value"],
        "duration_months": item["duration_months"],
        "member_limit": item["member_limit"],
        "monthly_contribution": item["monthly_contribution"],
        "status": "open",
        "lifecycle_status": item["lifecycle_status"],
        "description": f"A {item['duration_months']}-month savings chit fund.",
    }


def get_current_user(credentials, db):
    if credentials is None:
        return None
    payload = decode_access_token(credentials.credentials)
    if not payload:
        return None
    return db.get(User, int(payload["sub"]))


def require_admin(credentials: HTTPAuthorizationCredentials, db: Session) -> User:
    payload = decode_access_token(credentials.credentials)
    if not payload:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    user = db.get(User, int(payload["sub"]))
    if not user or user.user_type != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Admin access required")
    return user


@router.get("", response_model=list[ChitOut])
def list_chits(status: str | None = None):
    chits = [to_chit_out(index, item) for index, item in enumerate(load_chit_metadata(), start=1)]
    if status:
        chits = [chit for chit in chits if chit["status"] == status]
    return chits


@router.get("/{chit_id}/schedule", response_model=list[ChitScheduleOut])
def get_chit_schedule(
    chit_id: int,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_optional),
    db: Session = Depends(get_db),
):
    models = {1: NohaChit1, 2: NohaChit2, 3: NohaChit3, 4: NohaChit4, 5: NohaChit5, 6: NohaChit6}
    if chit_id not in models:
        raise HTTPException(404, "Chit not found")

    rows = db.query(models[chit_id]).order_by(models[chit_id].period).all()
    user = get_current_user(credentials, db)

    if user is None or user.user_type == "member":
        permission_rows = db.query(ChitMemberPermission).filter_by(chit_id=chit_id).all()
        permissions = {item.column_key: item.member_can_view for item in permission_rows}

        for row in rows:
            if not permissions.get("s_no", True):
                row.period = 0
            if not permissions.get("month", True):
                row.month_name = ""
            if not permissions.get("amount_normal", True):
                row.amount_normal = 0
            if not permissions.get("amount_lifted", True):
                row.amount_lifted = 0
            if not permissions.get("amount_you_get", True):
                row.amount_you_get = 0
            if not permissions.get("who_lifted", False):
                row.lifted_by = ""

    return rows


@router.get("/{chit_id}/permissions", response_model=list[ChitPermissionOut])
def get_permissions(chit_id: int, db: Session = Depends(get_db)):
    permissions = db.query(ChitMemberPermission).filter(ChitMemberPermission.chit_id == chit_id).all()
    if not permissions:
        return [
            ChitMemberPermission(chit_id=chit_id, column_key="s_no", member_can_view=True),
            ChitMemberPermission(chit_id=chit_id, column_key="month", member_can_view=True),
            ChitMemberPermission(chit_id=chit_id, column_key="amount_normal", member_can_view=True),
            ChitMemberPermission(chit_id=chit_id, column_key="amount_lifted", member_can_view=True),
            ChitMemberPermission(chit_id=chit_id, column_key="amount_you_get", member_can_view=True),
            ChitMemberPermission(chit_id=chit_id, column_key="who_lifted", member_can_view=False),
        ]
    return permissions


@router.put("/{chit_id}/permissions/{column_key}", response_model=ChitPermissionOut)
def update_permission(
    chit_id: int,
    column_key: str,
    payload: ChitPermissionUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    db: Session = Depends(get_db),
):
    allowed_columns = {"s_no", "month", "amount_normal", "amount_lifted", "amount_you_get", "who_lifted"}
    if column_key not in allowed_columns:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Unknown schedule column")

    payload_user = decode_access_token(credentials.credentials)
    if not payload_user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    user = db.get(User, int(payload_user["sub"]))
    if not user or user.user_type != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Admin access required")

    permission = db.query(ChitMemberPermission).filter_by(chit_id=chit_id, column_key=column_key).first()
    if not permission:
        permission = ChitMemberPermission(chit_id=chit_id, column_key=column_key)
        db.add(permission)
    permission.member_can_view = payload.member_can_view
    db.commit()
    db.refresh(permission)
    return permission


@router.get("/{chit_id}", response_model=ChitOut)
def get_chit(chit_id: int):
    metadata = load_chit_metadata()
    if chit_id not in range(1, 7):
        raise HTTPException(404, "Chit not found")
    return to_chit_out(chit_id, metadata[chit_id - 1])


@router.put("/{chit_id}", response_model=ChitOut)
def update_chit(
    chit_id: int,
    payload: ChitUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    db: Session = Depends(get_db),
):
    require_admin(credentials, db)
    if chit_id not in range(1, 7):
        raise HTTPException(404, "Chit not found")

    metadata_path = DATA_DIR / f"noha_chit_{chit_id}.json"
    item = json.loads(metadata_path.read_text(encoding="utf-8"))
    item.update(payload.model_dump())
    item["description"] = f"A {item['duration_months']}-month savings chit fund."
    metadata_path.write_text(json.dumps(item, indent=2), encoding="utf-8")

    return to_chit_out(chit_id, item)


@router.put("/{chit_id}/schedule/{period}", response_model=ChitScheduleOut)
def update_schedule_row(
    chit_id: int,
    period: int,
    payload: ChitScheduleUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    db: Session = Depends(get_db),
):
    require_admin(credentials, db)
    models = {1: NohaChit1, 2: NohaChit2, 3: NohaChit3, 4: NohaChit4, 5: NohaChit5, 6: NohaChit6}
    if chit_id not in models:
        raise HTTPException(404, "Chit not found")

    row = db.query(models[chit_id]).filter(models[chit_id].period == period).first()
    if not row:
        raise HTTPException(404, "Schedule row not found")
    for field, value in payload.model_dump().items():
        setattr(row, field, value)

    metadata_path = DATA_DIR / f"noha_chit_{chit_id}.json"
    item = json.loads(metadata_path.read_text(encoding="utf-8"))
    schedule_row = next((entry for entry in item["schedule"] if entry["period"] == period), None)
    if schedule_row:
        schedule_row.update(payload.model_dump())
        metadata_path.write_text(json.dumps(item, indent=2), encoding="utf-8")

    db.commit()
    db.refresh(row)
    return row


@router.get("/member/{phone}")
def member_details(phone: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        raise HTTPException(404, "Member not found")
    return {"name": user.name, "phone": user.phone, "user_type": user.user_type, "chits": [f"Noha Chit {number}" for number in range(1, 7)]}
