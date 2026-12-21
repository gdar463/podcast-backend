from uuid import UUID

from pydantic import BaseModel, Field


class PodcastCreateRequest(BaseModel):
    title: str = Field(max_length=100)
    author: str = Field(max_length=100)
    author_class: str | None = Field(min_length=2, max_length=2)
    content_type: str
    topics: list[int] | None


class PodcastCreateResponse(BaseModel):
    id: UUID
    url: str


class PodcastReuploadRequest(BaseModel):
    content_type: str


class PodcastTopicPut(BaseModel):
    topics: list[int]
