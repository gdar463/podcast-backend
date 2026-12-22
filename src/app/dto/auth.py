from pydantic import BaseModel, EmailStr, Field, field_validator


class AuthUrl(BaseModel):
    auth_url: str


class Token(BaseModel):
    access_token: str


class LoginRequest(BaseModel):
    email: EmailStr = Field(max_length=100)
    password: str = Field(max_length=100)


class ActivateRequest(BaseModel):
    email: EmailStr = Field(max_length=100)
    password: str = Field(max_length=100)
    invite_code: str = Field(pattern=r"^[0-9a-z]{8}$")

    @field_validator("invite_code", mode="before")
    @classmethod
    def validate_req(cls, code: str) -> str:
        return code.lower()
