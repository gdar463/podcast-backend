from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import CHAR, Column, ForeignKey, String, Table, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from model.base import SQLBase

if TYPE_CHECKING:
    from model.topic import Topic
    from model.user import User

podcast_topic = Table(
    "podcast_topic",
    SQLBase.metadata,
    Column("podcast_id", ForeignKey("podcast.id"), primary_key=True),
    Column("topic_id", ForeignKey("topic.id"), primary_key=True),
)


class Podcast(SQLBase):
    __tablename__ = "podcast"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    author_fullname: Mapped[str] = mapped_column(String(100))
    author_class: Mapped[str] = mapped_column(CHAR(2))
    uploaded_at: Mapped[datetime] = mapped_column(
        server_default=text("TIMEZONE('utc', NOW())")
    )

    object_link: Mapped[str] = mapped_column()

    uploader_id: Mapped[UUID] = mapped_column(ForeignKey("account.id"))
    uploader: Mapped["User"] = relationship(back_populates="podcasts")
    topics: Mapped[set["Topic"]] = relationship(
        secondary=podcast_topic, back_populates="podcasts"
    )
