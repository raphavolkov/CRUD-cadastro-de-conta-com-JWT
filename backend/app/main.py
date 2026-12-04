from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from .core.config import CORS_ORIGINS
from .limiter import limiter
from .routers import auth

app = FastAPI()

app.state.limiter = limiter


app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def rate_limit_exceeded_handler(
    request: Request,
    exc: Exception,
) -> Response:
    if isinstance(exc, RateLimitExceeded):
        return _rate_limit_exceeded_handler(request, exc)

    raise exc


app.add_exception_handler(
    RateLimitExceeded,
    rate_limit_exceeded_handler,
)

app.include_router(auth.router)


@app.get("/")
def root():
    return {"message": "Api no ar"}
