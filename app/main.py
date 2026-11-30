import logging

from fastapi import FastAPI

from app.core.config import LOG_LEVEL
from app.routers import auth


logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


app = FastAPI(
    title="Mindra Schedule",
    description="API de agendamento de serviços.",
    version="0.1.0.0",
)

app.include_router(auth.router)


@app.get("/")
def root():
    return {"message": "Mindra Schedule API"}
