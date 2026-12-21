from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.envelope import APIError, APIException, ErrorResponse
from app.routes import auth, podcasts, priv_podcasts, topics, users
from config import config
from db import init_db

app = FastAPI(
    title="Podcast Backend", dependencies=[Depends(init_db, scope="lifespan")]
)

app.include_router(auth.router, prefix=config.API_BASE)
app.include_router(podcasts.router, prefix=config.API_BASE)
app.include_router(priv_podcasts.router, prefix=config.API_BASE)
app.include_router(topics.router, prefix=config.API_BASE)
app.include_router(users.router, prefix=config.API_BASE)


@app.exception_handler(APIException)
async def api_exception_handler(_: Request, e: APIException) -> JSONResponse:
    body = ErrorResponse.from_enum(e.error)
    return JSONResponse(status_code=body.code, content=body.model_dump())


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    _: Request, e: RequestValidationError
) -> JSONResponse:
    body = ErrorResponse.from_enum(APIError.VALIDATION_ERROR)
    if config.ENV and config.ENV == "development":
        body.extra = jsonable_encoder({"detail": e.errors(), "body": e.body})
    return JSONResponse(status_code=body.code, content=body.model_dump())


@app.exception_handler(404)
async def not_found_handler(req: Request, _: HTTPException) -> JSONResponse:
    body = ErrorResponse.from_enum(APIError.NOT_FOUND)
    if config.ENV and config.ENV == "development":
        body.extra = jsonable_encoder({"url": req.url})
    return JSONResponse(status_code=body.code, content=body.model_dump())


@app.exception_handler(500)
async def internal_server_error_handler(req: Request, e: HTTPException) -> JSONResponse:
    body = ErrorResponse.from_enum(APIError.INTERNAL_SERVER_ERROR)
    if config.ENV and config.ENV == "development":
        body.extra = jsonable_encoder({"url": req.url, "detail": e.detail})
    return JSONResponse(status_code=body.code, content=body.model_dump())
