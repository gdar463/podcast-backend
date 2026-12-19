from enum import Enum
from typing import Annotated, Literal

from pydantic import BaseModel, Field


class APIError(Enum):
    INVALID_CREDS = ("invalid_creds", "Invalid email or password", 400)
    INACTIVE_USER = ("inactive_user", "User inactive", 400)
    INVALID_INVITE_CODE = ("invalid_invite_code", "Invalid invite code", 400)
    USER_ALREADY_ACTIVE = ("user_already_active", "User already active", 400)

    def __init__(self, reason: str, message: str, status: int) -> None:
        self.reason = reason
        self.message = message
        self.status = status


class OkResponse[T: BaseModel](BaseModel):
    status: Literal["ok"] = "ok"
    data: T


class ErrorResponse(BaseModel):
    status: Literal["error"] = "error"
    reason: str
    message: str

    @classmethod
    def from_enum(cls, error: APIError) -> "ErrorResponse":
        return cls(reason=error.reason, message=error.message)


type Envelope[T: BaseModel] = Annotated[
    OkResponse[T] | ErrorResponse, Field(discriminator="status")
]


def make_ok[T: BaseModel](data: T) -> OkResponse[T]:
    return OkResponse(data=data)


class APIException(Exception):
    def __init__(self, error: APIError) -> None:
        self.error = error
