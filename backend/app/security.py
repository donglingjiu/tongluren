from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .config import settings
from .database import get_db
from .models import User

ALG = "HS256"
bearer = HTTPBearer(auto_error=False)

def create_token(user_id: int) -> str:
    exp = datetime.now(timezone.utc) + timedelta(days=14)
    return jwt.encode({"sub": str(user_id), "exp": exp}, settings.jwt_secret, algorithm=ALG)

def get_current_user(cred: HTTPAuthorizationCredentials = Depends(bearer),
                     db: Session = Depends(get_db)) -> User:
    if cred is None:
        raise HTTPException(401, "未登录")
    try:
        uid = int(jwt.decode(cred.credentials, settings.jwt_secret, algorithms=[ALG])["sub"])
    except (JWTError, KeyError, ValueError):
        raise HTTPException(401, "登录态失效")
    user = db.get(User, uid)
    if not user:
        raise HTTPException(401, "用户不存在")
    return user
