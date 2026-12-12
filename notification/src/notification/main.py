from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware



from notification.config.settings import settings
from notification.api.routes import router

from notification.api.middleware.jwt_authentication_middleware import JWTAuthenticationMiddleware
from notification.api.middleware.exception_handler_middleware import ErrorHandlerMiddleware
from notification.config.container import container


app = FastAPI()

app.include_router(
    router,
    prefix="/api"
)

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "notification-service",
    }

app.add_middleware(
    JWTAuthenticationMiddleware,
    jwt_generator=container.jwt_generator(),
)

app.add_middleware(
    ErrorHandlerMiddleware,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_headers=["*"],
    allow_methods=["*"],
)

