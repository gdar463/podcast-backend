from fastapi import APIRouter
from sqlalchemy import delete, insert, select, update

import app.dto.topics as dto
from app.envelope import APIError, APIException, Envelope, make_ok
from db import DBSession
from model import Topic, UserType
from security import AuthedUser

router = APIRouter(prefix="/topics", tags=["topics"])


@router.get("")
def get_topics(session: DBSession) -> Envelope[dto.TopicList]:
    statement = select(Topic.id, Topic.name)
    topics = session.execute(statement).mappings().all()
    return make_ok(dto.TopicList(topics=topics))


@router.post("/create", status_code=201)
def a_create_topic(
    session: DBSession, user: AuthedUser, body: dto.A_TokenRequest
) -> Envelope[dto.A_TokenCreateResponse]:
    if user.user_type != UserType.ADMIN:
        raise APIException(APIError.FORBIDDEN)

    statement = insert(Topic).values(name=body.name).returning(Topic.id)
    id = session.execute(statement).scalar_one()
    session.commit()

    return make_ok(dto.A_TokenCreateResponse(id=id))


@router.patch("/{id}")
def a_edit_topic(
    session: DBSession, user: AuthedUser, id: int, body: dto.A_TokenRequest
) -> Envelope[dto.A_TokenEditResponse]:
    if user.user_type != UserType.ADMIN:
        raise APIException(APIError.FORBIDDEN)

    statement = (
        update(Topic).where(Topic.id == id).values(name=body.name).returning(Topic.id)
    )
    row = session.execute(statement).scalar_one_or_none()
    if not row:
        raise APIException(APIError.TOPIC_NOT_FOUND)
    session.commit()

    return make_ok(dto.A_TokenEditResponse(id=id, name=body.name))


@router.delete("/{id}", status_code=204)
def a_delete_topic(session: DBSession, user: AuthedUser, id: int):
    if user.user_type != UserType.ADMIN:
        raise APIException(APIError.FORBIDDEN)

    statement = delete(Topic).where(Topic.id == id).returning(Topic.id)
    result = session.execute(statement).scalar_one_or_none()
    if not result:
        raise APIException(APIError.TOPIC_NOT_FOUND)
    session.commit()
