import logging

from fastapi import FastAPI

from app.core.config import LOG_LEVEL


logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


app = FastAPI(
    title="Mindra Schedule",
    description="API de agendamento de serviços.",
    version="0.1.0.0",
)


@app.get("/")
def root():
    return {"message": "Mindra Schedule API"}
