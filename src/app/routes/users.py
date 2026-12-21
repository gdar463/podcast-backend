import uuid
from uuid import UUID

from fastapi import APIRouter
from sqlalchemy import insert, select, update

import app.dto.users as dto
from app.envelope import APIError, APIException, Envelope, make_ok
from db import DBSession
from model import User, UserType
from security import AuthedUser, generate_invite

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
def me(user: AuthedUser) -> Envelope[dto.UserResponse]:
    return make_ok(
        dto.UserResponse(
            id=user.id,
            name=user.name,
            surname=user.surname,
            email=user.email,
            created_at=user.created_at,
        )
    )


@router.get("")
def a_users(session: DBSession, user: AuthedUser) -> Envelope[dto.A_UserList]:
    if user.user_type != UserType.ADMIN:
        raise APIException(APIError.FORBIDDEN)

    statement = select(
        User.id,
        User.name,
        User.surname,
        User.email,
        User.created_at,
        User.user_type,
        User.is_active,
    )
    users = session.execute(statement).mappings().all()
    return make_ok(dto.A_UserList(users=users))


@router.post("/create", status_code=201)
def a_create(
    session: DBSession, user: AuthedUser, body: dto.A_UserCreate
) -> Envelope[dto.A_InviteCode]:
    if user.user_type != UserType.ADMIN:
        raise APIException(APIError.FORBIDDEN)

    statement = select(User).where(User.email == body.email)
    row = session.execute(statement).scalar_one_or_none()
    if row:
        raise APIException(APIError.USER_ALREADY_EXISTS)

    invite_code = generate_invite()
    statement = insert(User).values(
        id=uuid.uuid4(),
        name=body.name,
        surname=body.surname,
        email=body.email,
        user_type=body.user_type,
        invite_code=invite_code,
        is_active=False,
    )
    session.execute(statement)
    session.commit()

    return make_ok(dto.A_InviteCode(invite_code=invite_code))


@router.post("/{id}/reset-invite")
def a_reset_invite(
    session: DBSession, user: AuthedUser, id: UUID
) -> Envelope[dto.A_InviteCode]:
    if user.user_type != UserType.ADMIN:
        raise APIException(APIError.FORBIDDEN)

    if id == user.id:
        raise APIException(APIError.CANNOT_RESET_OWN_INVITE)

    statement = select(User).where(User.id == id)
    row = session.execute(statement).scalar_one_or_none()
    if not row:
        raise APIException(APIError.USER_NOT_FOUND)

    invite_code = generate_invite()
    statement = update(User).where(User.id == id).values(invite_code=invite_code)
    session.execute(statement)
    session.commit()

    return make_ok(dto.A_InviteCode(invite_code=invite_code))


@router.post("/{id}/deactivate", status_code=204)
def a_deactivate(session: DBSession, user: AuthedUser, id: UUID):
    if user.user_type != UserType.ADMIN:
        raise APIException(APIError.FORBIDDEN)

    if id == user.id:
        raise APIException(APIError.CANNOT_DEACTIVATE_THEMSELF)

    statement = select(User).where(User.id == id)
    row = session.execute(statement).scalar_one_or_none()
    if not row:
        raise APIException(APIError.USER_NOT_FOUND)
    elif not row.is_active:
        raise APIException(APIError.USER_ALREADY_DEACTIVATED)

    statement = update(User).where(User.id == id).values(password=None, is_active=False)
    session.execute(statement)
    session.commit()
