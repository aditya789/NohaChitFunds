from enum import Enum
from sqlalchemy import Boolean, Float, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class UserType(str, Enum):
    ADMIN = "admin"
    MEMBER = "member"


class LifecycleStatus(str, Enum):
    NEW = "new"
    RUNNING = "running"
    COMPLETED = "completed"


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    phone: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    user_type: Mapped[str] = mapped_column(String(20), default=UserType.MEMBER.value)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class NohaChit1(Base):
    __tablename__ = "noha_chit_1"
    __table_args__ = (UniqueConstraint("period", name="uq_noha_chit_1_period"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    period: Mapped[int] = mapped_column(Integer)
    month_name: Mapped[str] = mapped_column(String(30))
    amount_normal: Mapped[float] = mapped_column(Float)
    amount_lifted: Mapped[float] = mapped_column(Float)
    amount_you_get: Mapped[float] = mapped_column(Float)
    lifted_by: Mapped[str] = mapped_column(String(100), default="")
    status: Mapped[str] = mapped_column(String(20), default=LifecycleStatus.NEW.value)


class NohaChit2(Base):
    __tablename__ = "noha_chit_2"
    __table_args__ = (UniqueConstraint("period", name="uq_noha_chit_2_period"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    period: Mapped[int] = mapped_column(Integer)
    month_name: Mapped[str] = mapped_column(String(30))
    amount_normal: Mapped[float] = mapped_column(Float)
    amount_lifted: Mapped[float] = mapped_column(Float)
    amount_you_get: Mapped[float] = mapped_column(Float)
    lifted_by: Mapped[str] = mapped_column(String(100), default="")
    status: Mapped[str] = mapped_column(String(20), default=LifecycleStatus.NEW.value)


class NohaChit3(Base):
    __tablename__ = "noha_chit_3"
    __table_args__ = (UniqueConstraint("period", name="uq_noha_chit_3_period"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    period: Mapped[int] = mapped_column(Integer)
    month_name: Mapped[str] = mapped_column(String(30))
    amount_normal: Mapped[float] = mapped_column(Float)
    amount_lifted: Mapped[float] = mapped_column(Float)
    amount_you_get: Mapped[float] = mapped_column(Float)
    lifted_by: Mapped[str] = mapped_column(String(100), default="")
    status: Mapped[str] = mapped_column(String(20), default=LifecycleStatus.NEW.value)


class NohaChit4(Base):
    __tablename__ = "noha_chit_4"
    __table_args__ = (UniqueConstraint("period", name="uq_noha_chit_4_period"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    period: Mapped[int] = mapped_column(Integer)
    month_name: Mapped[str] = mapped_column(String(30))
    amount_normal: Mapped[float] = mapped_column(Float)
    amount_lifted: Mapped[float] = mapped_column(Float)
    amount_you_get: Mapped[float] = mapped_column(Float)
    lifted_by: Mapped[str] = mapped_column(String(100), default="")
    status: Mapped[str] = mapped_column(String(20), default=LifecycleStatus.NEW.value)


class NohaChit5(Base):
    __tablename__ = "noha_chit_5"
    __table_args__ = (UniqueConstraint("period", name="uq_noha_chit_5_period"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    period: Mapped[int] = mapped_column(Integer)
    month_name: Mapped[str] = mapped_column(String(30))
    amount_normal: Mapped[float] = mapped_column(Float)
    amount_lifted: Mapped[float] = mapped_column(Float)
    amount_you_get: Mapped[float] = mapped_column(Float)
    lifted_by: Mapped[str] = mapped_column(String(100), default="")
    status: Mapped[str] = mapped_column(String(20), default=LifecycleStatus.NEW.value)


class NohaChit6(Base):
    __tablename__ = "noha_chit_6"
    __table_args__ = (UniqueConstraint("period", name="uq_noha_chit_6_period"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    period: Mapped[int] = mapped_column(Integer)
    month_name: Mapped[str] = mapped_column(String(30))
    amount_normal: Mapped[float] = mapped_column(Float)
    amount_lifted: Mapped[float] = mapped_column(Float)
    amount_you_get: Mapped[float] = mapped_column(Float)
    lifted_by: Mapped[str] = mapped_column(String(100), default="")
    status: Mapped[str] = mapped_column(String(20), default=LifecycleStatus.NEW.value)


class ChitMemberPermission(Base):
    __tablename__ = "chit_member_permissions"
    __table_args__ = (UniqueConstraint("chit_id", "column_key", name="uq_chit_permission"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    chit_id: Mapped[int] = mapped_column(Integer)
    column_key: Mapped[str] = mapped_column(String(50))
    member_can_view: Mapped[bool] = mapped_column(Boolean, default=True)
