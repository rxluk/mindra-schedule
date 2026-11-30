import logging

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import CORS_ORIGINS, LOG_LEVEL, RATE_LIMIT_DEFAULT, RATE_LIMIT_WINDOW_SECONDS
from app.dependencies import rate_limit
from app.routers import appointments, auth, availability, persons, services


logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


app = FastAPI(
    title="Mindra Schedule",
    description="API de agendamento de serviços.",
    version="0.1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
    expose_headers=["Retry-After"],
)

default_rate_limit = [Depends(rate_limit(RATE_LIMIT_DEFAULT, RATE_LIMIT_WINDOW_SECONDS))]

app.include_router(auth.router)
app.include_router(persons.router, dependencies=default_rate_limit)
app.include_router(services.router, dependencies=default_rate_limit)
app.include_router(availability.router, dependencies=default_rate_limit)
app.include_router(appointments.router, dependencies=default_rate_limit)


@app.get("/")
def root():
    return {"message": "Mindra Schedule API"}
