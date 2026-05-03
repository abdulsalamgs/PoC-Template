from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    email: EmailStr
    full_name: str | None = None


class UserCreate(UserBase):
    is_admin: bool = False


class UserOut(UserBase):
    id: int
    is_admin: bool
    password_set: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChangePasswordIn(BaseModel):
    current_password: str = Field(min_length=1)
    new_password: str = Field(min_length=8)
