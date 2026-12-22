from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING
from uuid import UUID

from pydantic import EmailStr
from sqlalchemy import CHAR, String, text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from model.base import SQLBase

if TYPE_CHECKING:
    from model.podcast import Podcast


class UserType(Enum):
    GENERIC = "generic"  # only insert and update own uploads
    ADMIN = "admin"


class User(SQLBase):
    __tablename__ = "account"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column()
    surname: Mapped[str] = mapped_column()
    email: Mapped[EmailStr] = mapped_column(unique=True, index=True)
    password: Mapped[str | None] = mapped_column(String(255))
    user_type: Mapped[UserType] = mapped_column(SQLEnum(UserType, name="user_type"))
    created_at: Mapped[datetime] = mapped_column(
        server_default=text("TIMEZONE('utc', NOW())")
    )
    is_active: Mapped[bool] = mapped_column(server_default=text("TRUE"))

    invite_code: Mapped[str | None] = mapped_column(CHAR(8))
    google_info: Mapped[str] = mapped_column(String())

    podcasts: Mapped[list["Podcast"]] = relationship(back_populates="uploader")
