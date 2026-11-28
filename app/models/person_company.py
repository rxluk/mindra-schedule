from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.models.mixins import TimestampMixin


class PersonCompany(TimestampMixin, Base):
    __tablename__ = "person_companies"

    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id"),
        primary_key=True,
    )

    person_id: Mapped[int] = mapped_column(
        ForeignKey("persons.id"),
        primary_key=True,
    )