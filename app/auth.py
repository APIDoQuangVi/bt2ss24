from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.schemas import *
from app.models import *
from app.lib import *
import jwt
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError
import bcrypt
from datetime import datetime, timedelta


SECRET_KEY = "MY_SUPER_SECRET_KEY"
ALGORITHM = "HS256"
TOKEN_EXPIRE_TIME = 15


security = HTTPBearer()

# lấy payload của user hiện tại


def get_current_payload(creds: HTTPAuthorizationCredentials = Depends(security)):

    token = creds.credentials

    try:

        payload = jwt.decode(token, SECRET_KEY, algorithms=[
                             ALGORITHM] if ALGORITHM else ["HS256"])

        return payload

    except ExpiredSignatureError:
        # Bắt lỗi khi token quá hạn
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token đã hết hạn. Vui lòng đăng nhập lại!",
            headers={"WWW-Authenticate": "Bearer"},
        )

    except InvalidTokenError:
        # Bắt lỗi khi token giả mạo, sai secret key hoặc sai định dạng
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token không hợp lệ!",
            headers={"WWW-Authenticate": "Bearer"},
        )


# hashed_password
def hashed_password(password: str) -> str:

    salt = bcrypt.gensalt()

    hashed_password = bcrypt.hashpw(password.encode("utf-8"), salt)

    return hashed_password.decode("utf-8")

# verify password


def verify_password(password: str, hashed_password: str) -> bool:

    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )


def create_access_token(data: dict) -> str:

    to_encode = data.copy()

    expire_time = datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRE_TIME)

    to_encode.update({"exp": expire_time})

    token = jwt.encode(to_encode, SECRET_KEY, ALGORITHM)
    return token

# đăng kí tài khoản


def register_user_sv(user_inp: UserCreate, db: Session):

    # kiểm tra xem có tồn tại email chưa

    exists_email = db.query(User).filter(User.email == user_inp.email).first()

    if exists_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="email đã tồn tại trong hệ thống"
        )

    # ổn thì hashed_password r cho tạo
    user_dict = user_inp.model_dump()

    user_dict["hashed_password"] = hashed_password(user_inp.hashed_password)

    user_data = User(**user_dict)

    db.add(user_data)
    db.commit()
    db.refresh(user_data)

    return user_data


def login_user_sv(user_inp: LoginModel, db: Session):

    # kiểm tra xem email có tồn tại không
    user = db.query(User).filter(User.email == user_inp.email).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="email không tồn tại"
        )

    if not verify_password(user_inp.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="mật khẩu không đúng"
        )

    payload = {
        "sub": str(user.id),
        "email": user.email,
        "role_id": user.role_id
    }

    token = create_access_token(payload)

    return token
