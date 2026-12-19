from typing import TYPE_CHECKING

from sqlalchemy import Identity
from sqlalchemy.orm import Mapped, mapped_column, relationship

from model.base import SQLBase

if TYPE_CHECKING:
    from model.podcast import Podcast


class Topic(SQLBase):
    __tablename__ = "topic"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column()

    podcasts: Mapped[list["Podcast"]] = relationship(
        secondary="podcast_topic", back_populates="topics"
    )
