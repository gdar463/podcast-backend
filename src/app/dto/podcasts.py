from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from model.podcast import UploadState


class PodcastResponse(BaseModel):
    id: UUID
    title: str
    author: str
    author_class: str | None
    uploaded_at: datetime
    state: UploadState


class A_PodcastResponse(PodcastResponse):
    object_key: str
    uploader_name: str
    uploader_surname: str
    uploader_email: str


class PodcastListResponse(BaseModel):
    podcasts: list[PodcastResponse | A_PodcastResponse]


class PodcastDownload(BaseModel):
    url: str
