from enum import Enum
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from config import config


class APIError(Enum):
    INVALID_CREDS = ("invalid_creds", "Invalid email or password", 400)
    INACTIVE_USER = ("inactive_user", "User inactive", 400)
    INVALID_INVITE_CODE = ("invalid_invite_code", "Invalid invite code", 400)
    USER_ALREADY_ACTIVE = ("user_already_active", "User already active", 409)
    INVALID_TOKEN = ("unauthorized", "Unauthorized", 401)
    FORBIDDEN = ("forbidden", "Forbidden", 403)
    USER_ALREADY_EXISTS = ("user_already_exists", "User already exists", 409)
    CANNOT_RESET_OWN_INVITE = (
        "cannot_reset_own_invite",
        "Cannot reset own invite code",
        400,
    )
    CANNOT_DEACTIVATE_THEMSELF = (
        "cannot_deactivate_themself",
        "Cannot deactivate own account",
        400,
    )
    USER_NOT_FOUND = ("user_not_found", "User not found", 404)
    USER_ALREADY_DEACTIVATED = (
        "user_already_deactivated",
        "User already deactivated",
        400,
    )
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
    TOPIC_NOT_FOUND = ("topic_not_found", "Topic not found", 404)
    VALIDATION_ERROR = (
        "validation_error",
        "Request body/parameters don't follow the schema",
        422,
    )
    NOT_FOUND = ("not_found", "Not found", 404)
    INTERNAL_SERVER_ERROR = ("internal_server_error", "Unspecified server error", 500)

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
    code: int = Field(exclude=True)
    extra: dict | None = Field(
        default=None, exclude_if=lambda _: config.ENV != "development"
    )

    @classmethod
    def from_enum(cls, error: APIError) -> "ErrorResponse":
        return cls(reason=error.reason, message=error.message, code=error.status)


type Envelope[T: BaseModel] = Annotated[
    OkResponse[T] | ErrorResponse, Field(discriminator="status")
]


def make_ok[T: BaseModel](data: T) -> OkResponse[T]:
    return OkResponse(data=data)


class APIException(Exception):
    def __init__(self, error: APIError) -> None:
        self.error = error
