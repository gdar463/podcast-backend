from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse

from app.envelope import APIException, ErrorResponse
from app.routes import auth, podcasts, priv_podcasts, users
from config import config
from db import init_db

app = FastAPI(
    title="Podcast Backend", dependencies=[Depends(init_db, scope="lifespan")]
)

app.include_router(auth.router, prefix=config.API_BASE)
app.include_router(users.router, prefix=config.API_BASE)
app.include_router(podcasts.router, prefix=config.API_BASE)
app.include_router(priv_podcasts.router, prefix=config.API_BASE)


@app.exception_handler(APIException)
async def api_exception_handler(_: Request, e: APIException) -> JSONResponse:
    body = ErrorResponse.from_enum(e.error)
    return JSONResponse(status_code=e.error.status, content=body.model_dump())
