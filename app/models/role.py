from enum import Enum

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.models.mixins import TimestampMixin


class RoleName(str, Enum):
    OWNER = "owner"
    PROFESSIONAL = "professional"
    CLIENT = "client"


class Role(TimestampMixin, Base):
    __tablename__ = "roles"

    __table_args__ = (
        UniqueConstraint("company_id", "name"),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id"),
        nullable=False,
    )