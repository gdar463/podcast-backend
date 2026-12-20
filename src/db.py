import uuid
from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine, insert, select
from sqlalchemy.orm import Session

from config import config
from model.user import User, UserType

engine = create_engine(str(config.DATABASE_URL), pool_pre_ping=True)


def get_session() -> Generator[Session]:
    with Session(engine, autoflush=True) as session:
        yield session


DBSession = Annotated[Session, Depends(get_session)]


def init_db() -> None:
    with Session(engine) as session:
        statement = select(User).where(User.email == config.INIT_ADMIN_EMAIL)
        row = session.execute(statement).scalar_one_or_none()
        if not row:
            statement = insert(User).values(
                id=uuid.uuid4(),
                name="Admin",
                surname="",
                email=config.INIT_ADMIN_EMAIL,
                user_type=UserType.ADMIN,
                invite_code=config.INIT_ADMIN_INVITE_CODE,
            )
            session.execute(statement)
            session.commit()
            session.flush()
