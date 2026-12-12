from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8)


class UserOut(BaseModel):
    id: int
    name: str
    phone: str
    user_type: str
    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    phone: str = Field(min_length=1, max_length=100)
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ChitOut(BaseModel):
    id: int
    name: str
    code: str
    total_value: float
    duration_months: int
    member_limit: int
    monthly_contribution: float
    status: str
    lifecycle_status: str
    description: str
    model_config = {"from_attributes": True}


class ChitPermissionOut(BaseModel):
    chit_id: int
    column_key: str
    member_can_view: bool
    model_config = {"from_attributes": True}


class ChitPermissionUpdate(BaseModel):
    member_can_view: bool


class ChitUpdate(BaseModel):
    name: str
    code: str
    total_value: float
    duration_months: int
    member_limit: int
    monthly_contribution: float
    lifecycle_status: str


class ChitScheduleUpdate(BaseModel):
    month_name: str
    amount_normal: float
    amount_lifted: float
    amount_you_get: float
    lifted_by: str = ""
    status: str = "new"


class ChitScheduleOut(BaseModel):
    period: int
    month_name: str
    amount_normal: float
    amount_lifted: float
    amount_you_get: float
    lifted_by: str
    status: str
    model_config = {"from_attributes": True}
