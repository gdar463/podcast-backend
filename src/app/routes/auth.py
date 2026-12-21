from datetime import datetime, timedelta

from fastapi import APIRouter
from sqlalchemy import select, update

import app.dto.auth as dto
import security
from app.envelope import APIError, APIException, Envelope, make_ok
from config import config
from db import DBSession
from model import User
from security import AuthedUser

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login(session: DBSession, body: dto.LoginRequest) -> Envelope[dto.Token]:
    statement = select(User).where(User.email == body.email)
    row = session.execute(statement).scalar_one_or_none()

    if not row:
        raise APIException(APIError.INVALID_CREDS)
    elif not row.password or not row.is_active:
        raise APIException(APIError.INACTIVE_USER)

    valid, new_hash = security.verify_pass(body.password, row.password)
    if not valid:
        raise APIException(APIError.INVALID_CREDS)

    if new_hash:
        statement = (
            update(User).where(User.email == body.email).values(password=new_hash)
        )
        session.execute(statement)
        session.commit()

    expiry_delta = timedelta(minutes=config.TOKEN_EXPIRE_MINUTES)
    access_token = security.create_token(row.id, datetime.now() + expiry_delta)
    return make_ok(dto.Token(access_token=access_token))


@router.post("/activate")
def activate(session: DBSession, body: dto.ActivateRequest) -> Envelope[dto.Token]:
    statement = select(User).where(User.email == body.email)
    row = session.execute(statement).scalar_one_or_none()

    if not row:
        raise APIException(APIError.INVALID_CREDS)
    elif row.password:
        raise APIException(APIError.USER_ALREADY_ACTIVE)
    elif row.invite_code != body.invite_code:
        raise APIException(APIError.INVALID_INVITE_CODE)

    hashed = security.hash_pass(body.password)
    statement = (
        update(User)
        .where(User.email == body.email)
        .values(password=hashed, is_active=True, invite_code=None)
    )
    session.execute(statement)
    session.commit()

    expiry_delta = timedelta(minutes=config.TOKEN_EXPIRE_MINUTES)
    access_token = security.create_token(row.id, datetime.now() + expiry_delta)
    return make_ok(dto.Token(access_token=access_token))


@router.post("/refresh")
def refresh(user: AuthedUser) -> Envelope[dto.Token]:
    expiry_delta = timedelta(minutes=config.TOKEN_EXPIRE_MINUTES)
    access_token = security.create_token(user.id, datetime.now() + expiry_delta)
    return make_ok(dto.Token(access_token=access_token))
