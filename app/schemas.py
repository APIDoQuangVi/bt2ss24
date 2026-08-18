from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    email: EmailStr
    hashed_password: str
    role_id: int


class LoginModel(BaseModel):
    email: str
    password: str
