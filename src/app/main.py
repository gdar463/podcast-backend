from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.envelope import APIException, ErrorResponse
from app.routes import auth
from config import config

app = FastAPI(title="Podcast Backend")

app.include_router(auth.router, prefix=config.API_BASE)


@app.exception_handler(APIException)
async def api_exception_handler(_: Request, e: APIException) -> JSONResponse:
    body = ErrorResponse.from_enum(e.error)
    return JSONResponse(status_code=e.error.status, content=body.model_dump())
