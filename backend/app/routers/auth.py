from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, UserType
from app.schemas import LoginRequest, TokenOut, UserCreate, UserOut
from app.security import create_access_token, decode_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])
bearer = HTTPBearer()


@router.post("/register", response_model=UserOut, status_code=201)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    identifier = payload.phone.strip()
    if not identifier:
        raise HTTPException(400, "Username or mobile number is required")
    if db.query(User).filter(User.phone == identifier).first():
        raise HTTPException(409, "Username or mobile number already registered")
    user = User(name=payload.name.strip(), phone=identifier, hashed_password=hash_password(payload.password), user_type=UserType.MEMBER.value)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenOut)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    identifier = payload.phone.strip()
    user = db.query(User).filter(User.phone == identifier, User.is_active == True).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid username/mobile number or password")
    return TokenOut(access_token=create_access_token(str(user.id), user.user_type))


@router.get("/me", response_model=UserOut)
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)):
    payload = decode_access_token(credentials.credentials)
    if not payload:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    user = db.get(User, int(payload["sub"]))
    if not user or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found")
    return user
