from datetime import date, time

from pydantic import BaseModel, ConfigDict


class AppointmentCreate(BaseModel):
    slot_id: int
    service_id: int
    client_person_id: int
    day: date
    start_time: time


class AppointmentUpdate(BaseModel):
    slot_id: int
    service_id: int
    day: date
    start_time: time


class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slot_id: int
    service_id: int
    client_person_id: int
    day: date
    start_time: time
    end_time: time
    status: str