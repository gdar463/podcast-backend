import urllib.parse
from uuid import UUID

from fastapi import APIRouter
from sqlalchemy import func, select, update

import app.dto.podcasts as dto
from app.envelope import APIError, APIException, Envelope, make_ok
from config import config
from db import DBSession
from model import Podcast, UploadState, User, UserType, podcast_topic
from s3 import S3Session, has_object
from security import OptionallyAuthedUser

router = APIRouter(prefix="/podcasts", tags=["podcasts"])


@router.get("")
def list_podcasts(
    session: DBSession, user: OptionallyAuthedUser
) -> Envelope[dto.PodcastListResponse]:
    if user and user.user_type == UserType.ADMIN:
        statement = (
            select(
                Podcast.id,
                Podcast.title,
                Podcast.author_fullname.label("author"),
                Podcast.author_class,
                Podcast.uploaded_at,
                Podcast.object_key,
                Podcast.state,
                User.name.label("uploader_name"),
                User.surname.label("uploader_surname"),
                User.email.label("uploader_email"),
                func.coalesce(
                    func.array_agg(podcast_topic.c.topic_id).filter(
                        podcast_topic.c.topic_id.is_not(None)
                    ),
                    [],
                ).label("topics"),
            )
            .join_from(Podcast, User, Podcast.uploader_id == User.id)
            .outerjoin(podcast_topic, Podcast.id == podcast_topic.c.podcast_id)
            .group_by(Podcast.id, User.id)
        )
    else:
        statement = (
            select(
                Podcast.id,
                Podcast.title,
                Podcast.author_fullname.label("author"),
                Podcast.author_class,
                Podcast.uploaded_at,
                Podcast.state,
                func.coalesce(
                    func.array_agg(podcast_topic.c.topic_id).filter(
                        podcast_topic.c.topic_id.is_not(None)
                    ),
                    [],
                ).label("topics"),
            )
            .outerjoin(podcast_topic, Podcast.id == podcast_topic.c.podcast_id)
            .group_by(Podcast.id)
        )
    podcasts = session.execute(statement).mappings().all()

    return make_ok(dto.PodcastListResponse(podcasts=podcasts))


@router.get("/{id}/download")
def download(
    session: DBSession, s3: S3Session, id: UUID
) -> Envelope[dto.PodcastDownload]:
    statement = select(Podcast).where(Podcast.id == id)
    podcast = session.execute(statement).scalar_one_or_none()
    if not podcast:
        raise APIException(APIError.PODCAST_NOT_FOUND)
    elif podcast.state != UploadState.CONFIRMED:
        if has_object(s3, config.S3_BUCKET, podcast.object_key):
            statement = (
                update(Podcast)
                .where(Podcast.id == id)
                .values(state=UploadState.CONFIRMED)
            )
            session.execute(statement)
            session.commit()
        else:
            raise APIException(APIError.PODCAST_NOT_FOUND)

    signed_url = urllib.parse.unquote(
        s3.generate_presigned_url(
            "get_object", Params={"Bucket": config.S3_BUCKET, "Key": podcast.object_key}
        )
    )

    return make_ok(dto.PodcastDownload(url=signed_url))
