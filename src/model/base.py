import uuid

import sqlalchemy
from pydantic import EmailStr
from sqlalchemy import INT, Boolean, MetaData, String
from sqlalchemy.orm import DeclarativeBase


class SQLBase(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ix": "%(table_name)s_ix_%(column_0_name)s",
            "uq": "%(table_name)s_uq_%(column_0_name)s",
            "ck": "%(table_name)s_ck_`%(constraint_name)s`",
            "fk": "%(table_name)s_fx_%(column_0_label)s",
            "pk": "%(table_name)s_px",
        }
    )
    type_annotation_map = {
        int: INT,
        str: String(50),
        EmailStr: String(100),
        uuid.UUID: sqlalchemy.UUID,
        bool: Boolean,
    }
