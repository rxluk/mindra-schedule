
from decimal import Decimal
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)


ServiceName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=3,
        max_length=150,
    ),
]

ServiceDescription = Annotated[
    str | None,
    StringConstraints(
        strip_whitespace=True,
        max_length=1000,
    ),
]

ServiceDuration = Annotated[
    int,
    Field(gt=0, le=1440),
]

ServicePrice = Annotated[
    Decimal,
    Field(ge=0, max_digits=10, decimal_places=2),
]


class ServiceBase(BaseModel):
    name: ServiceName
    description: ServiceDescription = None
    duration_minutes: ServiceDuration
    price: ServicePrice


class ServiceCreate(ServiceBase):
    pass


class ServiceUpdate(ServiceBase):
    pass


class ServiceResponse(ServiceBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
