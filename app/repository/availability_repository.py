
from datetime import time

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.appointment import Appointment
from app.models.available_day import AvailableDay
from app.models.person_company import PersonCompany
from app.models.slot import Slot


class AvailabilityRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, slot: Slot) -> Slot:
        self.db.add(slot)
        self.db.flush()
        return slot

    def create_available_day(
        self,
        available_day: AvailableDay,
    ) -> AvailableDay:
        self.db.add(available_day)
        self.db.flush()
        return available_day

    def has_overlap(
        self,
        company_id: int,
        person_id: int,
        start_time: time,
        end_time: time,
        days: list[str],
        exclude_slot_id: int | None = None,
    ) -> bool:
        statement = (
            select(Slot.id)
            .join(AvailableDay, AvailableDay.slot_id == Slot.id)
            .join(
                PersonCompany,
                PersonCompany.person_id == Slot.person_id,
            )
            .where(
                PersonCompany.company_id == company_id,
                Slot.person_id == person_id,
                AvailableDay.day.in_(days),
                Slot.start_time < end_time,
                Slot.end_time > start_time,
            )
        )

        if exclude_slot_id is not None:
            statement = statement.where(Slot.id != exclude_slot_id)

        return self.db.scalar(statement) is not None

    def has_appointments(self, slot_id: int) -> bool:
        statement = (
            select(Appointment.id)
            .where(Appointment.slot_id == slot_id)
            .limit(1)
        )

        return self.db.scalar(statement) is not None

    def get_by_id(
        self,
        company_id: int,
        slot_id: int,
    ) -> Slot | None:
        statement = (
            select(Slot)
            .join(
                PersonCompany,
                PersonCompany.person_id == Slot.person_id,
            )
            .where(
                PersonCompany.company_id == company_id,
                Slot.id == slot_id,
            )
        )

        return self.db.scalar(statement)

    def get_by_company(self, company_id: int) -> list[Slot]:
        statement = (
            select(Slot)
            .join(
                PersonCompany,
                PersonCompany.person_id == Slot.person_id,
            )
            .where(PersonCompany.company_id == company_id)
            .order_by(Slot.start_time)
        )

        return list(self.db.scalars(statement).all())

    def get_by_person(
        self,
        company_id: int,
        person_id: int,
    ) -> list[Slot]:
        statement = (
            select(Slot)
            .join(
                PersonCompany,
                PersonCompany.person_id == Slot.person_id,
            )
            .where(
                PersonCompany.company_id == company_id,
                Slot.person_id == person_id,
            )
            .order_by(Slot.start_time)
        )

        return list(self.db.scalars(statement).all())

    def get_available_days(
        self,
        company_id: int,
        slot_id: int,
    ) -> list[AvailableDay]:
        statement = (
            select(AvailableDay)
            .join(Slot, AvailableDay.slot_id == Slot.id)
            .join(
                PersonCompany,
                PersonCompany.person_id == Slot.person_id,
            )
            .where(
                PersonCompany.company_id == company_id,
                Slot.id == slot_id,
            )
            .order_by(AvailableDay.day)
        )

        return list(self.db.scalars(statement).all())

    def update(self, slot: Slot) -> Slot:
        self.db.flush()
        return slot

    def update_available_day(
        self,
        available_day: AvailableDay,
    ) -> AvailableDay:
        self.db.flush()
        return available_day

    def delete_available_day(self, available_day: AvailableDay) -> None:
        self.db.delete(available_day)
        self.db.flush()

    def delete(self, slot: Slot) -> None:
        self.db.delete(slot)
        self.db.flush()
