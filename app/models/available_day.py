from enum import Enum

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.models.mixins import TimestampMixin


class Weekday(str, Enum):
    MONDAY = "monday"
    TUESDAY = "tuesday"
    WEDNESDAY = "wednesday"
    THURSDAY = "thursday"
    FRIDAY = "friday"
    SATURDAY = "saturday"
    SUNDAY = "sunday"


class AvailableDay(TimestampMixin, Base):
    __tablename__ = "available_days"

    __table_args__ = (
        UniqueConstraint("slot_id", "day"),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    day: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )

    slot_id: Mapped[int] = mapped_column(
        ForeignKey("slots.id"),
        nullable=False,
    )