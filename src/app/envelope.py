from enum import Enum
from typing import Annotated, Literal

from pydantic import BaseModel, Field


class APIError(Enum):
    INVALID_CREDS = ("invalid_creds", "Invalid email or password", 400)
    INACTIVE_USER = ("inactive_user", "User inactive", 400)
    INVALID_INVITE_CODE = ("invalid_invite_code", "Invalid invite code", 400)
    USER_ALREADY_ACTIVE = ("user_already_active", "User already active", 400)
    INVALID_TOKEN = ("unauthorized", "Unauthorized", 401)
    FORBIDDEN = ("forbidden", "Forbidden", 403)
    USER_ALREADY_EXISTS = ("user_already_exists", "User already exists", 400)
    CANNOT_RESET_OWN_INVITE = (
        "cannot_reset_own_invite",
        "Cannot reset own invite code",
        400,
    )
    USER_NOT_FOUND = ("user_not_found", "User not found", 404)
    UNSUPPORTED_CONTENT_TYPE = (
        "unsupported_content_type",
        "Content Type unsupported",
        400,
    )
    PODCAST_NOT_FOUND = ("podcast_not_found", "Podcast not found", 404)
    PODCAST_ALREADY_UPLOADED = (
        "podcast_already_uploaded",
        "Podcast audio file already uplaoded",
        409,
    )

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
