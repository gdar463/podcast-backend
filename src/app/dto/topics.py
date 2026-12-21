from pydantic import BaseModel, Field


class TopicResponse(BaseModel):
    id: int
    name: str


class TopicList(BaseModel):
    topics: list[TopicResponse]


class A_TokenRequest(BaseModel):
    name: str = Field(max_length=50)


class A_TokenCreateResponse(BaseModel):
    id: int


class A_TokenEditResponse(BaseModel):
    id: int
    name: str
