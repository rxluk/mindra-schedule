
from datetime import time
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
)

from app.models.available_day import Weekday


def validate_unique_days(days: list[Weekday]) -> list[Weekday]:
    if len(days) != len(set(days)):
        raise ValueError("Duplicate weekdays are not allowed.")

    return days


Days = Annotated[
    list[Weekday],
    Field(min_length=1),
    AfterValidator(validate_unique_days),
]


class SlotDayBase(BaseModel):
    day: Weekday


class SlotDayCreate(SlotDayBase):
    pass


class SlotDayResponse(SlotDayBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class SlotBase(BaseModel):
    start_time: time
    end_time: time


class SlotCreate(SlotBase):
    days: Days


class SlotUpdate(SlotBase):
    days: Days


class SlotResponse(SlotBase):
    id: int
    person_id: int
    available_days: list[SlotDayResponse]
