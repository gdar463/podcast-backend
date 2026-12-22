import random
import string
from datetime import datetime
from typing import Annotated, Any

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher
from sqlalchemy import select

from app.envelope import APIError, APIException
from config import config
from db import DBSession
from model import User

hasher = PasswordHash((Argon2Hasher(), BcryptHasher()))

ALGO = "HS256"


def create_token(sub: str | Any, exp: datetime) -> str:
    to_encode = {"exp": exp, "sub": str(sub)}
    encoded = jwt.encode(to_encode, config.SECRET_KEY, algorithm=ALGO)
    return encoded


def decode_token(to_decode: str) -> str | None:
    try:
        decoded = jwt.decode(to_decode, config.SECRET_KEY, algorithms=[ALGO])
    except jwt.PyJWTError:
        return None
    return decoded["sub"]


def generate_invite() -> str:
    return "".join(random.choices(string.ascii_lowercase + string.digits, k=8))


def verify_pass(plain: str, hashed: str) -> tuple[bool, str | None]:
    return hasher.verify_and_update(plain, hashed)


def hash_pass(plain: str) -> str:
    return hasher.hash(plain)


bearer_scheme = HTTPBearer(auto_error=False)


def get_user(
    session: DBSession,
    token: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> User | None:
    if not token:
        return None

    user_id = decode_token(token.credentials)
    if not user_id:
        return None

    statement = select(User).where(User.id == user_id)
    user = session.execute(statement).scalar_one_or_none()
    return user


def authenticate(
    session: DBSession,
    token: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> User:
    user = get_user(session, token)
    if not user:
        raise APIException(APIError.INVALID_TOKEN)
    return user


OptionallyAuthedUser = Annotated[User | None, Depends(get_user)]
AuthedUser = Annotated[User, Depends(authenticate)]


def get_keys() -> RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


RSAKey = Annotated[RSAPrivateKey, Depends(get_keys, scope="lifespan")]
