import urllib.parse
import uuid

from fastapi import APIRouter
from sqlalchemy import insert, select, update

import app.dto.priv_podcasts as dto
from app.envelope import APIError, APIException, Envelope, make_ok
from config import config
from db import DBSession
from model import Podcast, UserType
from model.podcast import UploadState
from s3 import S3Session, has_object
from security import AuthedUser

router = APIRouter(prefix="/podcasts", tags=["podcasts", "private"])


ALLOWED_CONTENT_TYPES = {"audio/mpeg": ".mp3"}


@router.post("/create")
def priv_upload(
    session: DBSession, s3: S3Session, user: AuthedUser, body: dto.PodcastCreateRequest
) -> Envelope[dto.PodcastCreateResponse]:
    if body.content_type not in ALLOWED_CONTENT_TYPES.keys():
        raise APIException(APIError.UNSUPPORTED_CONTENT_TYPE)

    id = uuid.uuid4()
    object_key = str(uuid.uuid4()) + ALLOWED_CONTENT_TYPES[body.content_type]

    signed_url = urllib.parse.unquote(
        s3.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": config.S3_BUCKET,
                "Key": object_key,
                "ContentType": body.content_type,
            },
        )
    )

    statement = insert(Podcast).values(
        id=id,
        title=body.title,
        author_fullname=body.author,
        author_class=body.author_class,
        object_key=object_key,
        state=UploadState.URL_READY,
        uploader_id=user.id,
    )
    session.execute(statement)
    session.commit()

    return make_ok(dto.PodcastCreateResponse(id=id, url=signed_url))


@router.post("/{id}/reupload")
def priv_reupload(
    session: DBSession,
    s3: S3Session,
    user: AuthedUser,
    body: dto.PodcastReuploadRequest,
    id: str,
) -> Envelope[dto.PodcastCreateResponse]:
    if body.content_type not in ALLOWED_CONTENT_TYPES.keys():
        raise APIException(APIError.UNSUPPORTED_CONTENT_TYPE)

    statement = select(Podcast).where(Podcast.id == id)
    podcast = session.execute(statement).scalar_one_or_none()
    if not podcast:
        raise APIException(APIError.PODCAST_NOT_FOUND)
    elif user.user_type != UserType.ADMIN and podcast.uploader_id != user.id:
        raise APIException(APIError.FORBIDDEN)
    elif podcast.state == UploadState.CONFIRMED:
        raise APIException(APIError.PODCAST_ALREADY_UPLOADED)

    if has_object(s3, config.S3_BUCKET, podcast.object_key):
        statement = (
            update(Podcast).where(Podcast.id == id).values(state=UploadState.CONFIRMED)
        )
        session.execute(statement)
        session.commit()
        raise APIException(APIError.PODCAST_ALREADY_UPLOADED)

    signed_url = urllib.parse.unquote(
        s3.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": config.S3_BUCKET,
                "Key": podcast.object_key,
                "ContentType": body.content_type,
            },
        )
    )

    return make_ok(dto.PodcastCreateResponse(id=id, url=signed_url))
