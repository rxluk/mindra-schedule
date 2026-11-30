
from datetime import date
from typing import Annotated

import phonenumbers

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)


def validate_phone_number(value: str) -> str:
    try:
        phone = phonenumbers.parse(value, "BR")
    except phonenumbers.NumberParseException:
        raise ValueError("Invalid phone number.") from None

    if not phonenumbers.is_valid_number(phone):
        raise ValueError("Invalid phone number.")

    if phone.country_code != 55:
        raise ValueError("Phone number must be Brazilian.")

    return phonenumbers.format_number(
        phone,
        phonenumbers.PhoneNumberFormat.E164,
    )


def validate_birth_date(value: date | None) -> date | None:
    if value is not None and value > date.today():
        raise ValueError("Birth date cannot be in the future.")

    return value


PersonName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=3,
        max_length=150,
    ),
]

Email = Annotated[
    EmailStr,
    Field(max_length=255),
]

PhoneNumber = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=8,
        max_length=25,
    ),
    AfterValidator(validate_phone_number),
]

BirthDate = Annotated[
    date | None,
    AfterValidator(validate_birth_date),
]


class PersonBase(BaseModel):
    name: PersonName
    email: Email
    phone_number: PhoneNumber
    birth_date: BirthDate = None


class PersonCreate(PersonBase):
    pass


class PersonUpdate(PersonBase):
    pass


class PersonResponse(PersonBase):
    model_config = ConfigDict(from_attributes=True)

    id: int