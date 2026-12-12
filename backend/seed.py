import json
from pathlib import Path

from sqlalchemy import text

from app.database import Base, SessionLocal, engine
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
from app.security import hash_password

Base.metadata.create_all(bind=engine)

with engine.begin() as connection:
    connection.execute(text("DROP TABLE IF EXISTS memberships"))
    connection.execute(text("DROP TABLE IF EXISTS chit_schedules"))
    connection.execute(text("DROP TABLE IF EXISTS chits"))

db = SessionLocal()
data_dir = Path(__file__).resolve().parent.parent / "data"

users = json.loads((data_dir / "users.json").read_text(encoding="utf-8"))["users"]
for item in users:
    user = db.query(User).filter(User.phone == item["phone"]).first()
    if not user:
        db.add(User(
            name=item["name"],
            phone=item["phone"],
            hashed_password=hash_password(item["password"]),
            user_type=item["user_type"],
            is_active=item["is_active"],
        ))
    else:
        user.name = item["name"]
        user.user_type = item["user_type"]
        user.is_active = item["is_active"]

chit_models = {
    1: NohaChit1,
    2: NohaChit2,
    3: NohaChit3,
    4: NohaChit4,
    5: NohaChit5,
    6: NohaChit6,
}

for number, model in chit_models.items():
    chit = json.loads((data_dir / f"noha_chit_{number}.json").read_text(encoding="utf-8"))
    db.query(model).delete()
    db.add_all([
        model(
            period=row["period"],
            month_name=row["month_name"],
            amount_normal=row["amount_normal"],
            amount_lifted=row["amount_lifted"],
            amount_you_get=row["amount_you_get"],
            lifted_by=row["lifted_by"],
            status=row["status"],
        )
        for row in chit["schedule"]
    ])

permissions = json.loads((data_dir / "permissions.json").read_text(encoding="utf-8"))["permissions"]
for item in permissions:
    permission = db.query(ChitMemberPermission).filter_by(
        chit_id=item["chit_id"],
        column_key=item["column_key"],
    ).first()
    if not permission:
        db.add(ChitMemberPermission(**item))

db.commit()
db.close()
print("Seed data created")
