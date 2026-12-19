from datetime import datetime
from typing import Any

import jwt
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher

from config import config

hasher = PasswordHash((Argon2Hasher(), BcryptHasher()))

ALGO = "HS256"


def create_token(sub: str | Any, exp: datetime) -> str:
    to_encode = {"exp": exp, "sub": str(sub)}
    encoded = jwt.encode(to_encode, config.SECRET_KEY, algorithm=ALGO)
    return encoded


def verify_pass(plain: str, hashed: str) -> tuple[bool, str | None]:
    return hasher.verify_and_update(plain, hashed)


def hash_pass(plain: str) -> str:
    return hasher.hash(plain)
