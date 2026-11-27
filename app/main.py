from fastapi import FastAPI


app = FastAPI(
    title="Mindra Schedule",
    description="API de agendamento de serviços.",
    version="0.1.0.0",
)


@app.get("/")
def root():
    return {"message": "Mindra Schedule API"}
