from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator

from model import UserType


class UserResponse(BaseModel):
    id: UUID
    name: str
    surname: str
    email: EmailStr
    created_at: datetime


class A_UserResponse(UserResponse):
    user_type: UserType
    is_active: bool


class A_UserList(BaseModel):
    users: list[A_UserResponse]


class A_UserCreate(BaseModel):
    name: str = Field(max_length=50)
    surname: str = Field(max_length=50)
    email: EmailStr = Field(max_length=100)
    user_type: UserType


class A_InviteCode(BaseModel):
    invite_code: str

    @field_validator("invite_code", mode="before")
    @classmethod
    def validate_req(cls, code: str) -> str:
        return code.lower()
