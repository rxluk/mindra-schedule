
from datetime import date, time

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.appointment import Appointment, AppointmentStatus
from app.models.person_company import PersonCompany
from app.models.slot import Slot


class AppointmentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, appointment: Appointment) -> Appointment:
        self.db.add(appointment)
        self.db.flush()
        return appointment

    def has_conflict(
        self,
        company_id: int,
        person_id: int,
        day: date,
        start_time: time,
        end_time: time,
        exclude_appointment_id: int | None = None,
    ) -> bool:
        statement = (
            select(Appointment.id)
            .join(Slot, Appointment.slot_id == Slot.id)
            .join(
                PersonCompany,
                PersonCompany.person_id == Slot.person_id,
            )
            .where(
                PersonCompany.company_id == company_id,
                Slot.person_id == person_id,
                Appointment.day == day,
                Appointment.status == AppointmentStatus.SCHEDULED.value,
                Appointment.start_time < end_time,
                Appointment.end_time > start_time,
            )
        )

        if exclude_appointment_id is not None:
            statement = statement.where(
                Appointment.id != exclude_appointment_id
            )

        return self.db.scalar(statement) is not None

    def get_by_id(
        self,
        company_id: int,
        appointment_id: int,
    ) -> Appointment | None:
        statement = (
            select(Appointment)
            .join(Slot, Appointment.slot_id == Slot.id)
            .join(
                PersonCompany,
                PersonCompany.person_id == Slot.person_id,
            )
            .where(
                PersonCompany.company_id == company_id,
                Appointment.id == appointment_id,
            )
        )

        return self.db.scalar(statement)

    def get_by_company(
        self,
        company_id: int,
    ) -> list[Appointment]:
        statement = (
            select(Appointment)
            .join(Slot, Appointment.slot_id == Slot.id)
            .join(
                PersonCompany,
                PersonCompany.person_id == Slot.person_id,
            )
            .where(PersonCompany.company_id == company_id)
            .order_by(Appointment.day, Appointment.start_time)
        )

        return list(self.db.scalars(statement).all())

    def get_by_person(
        self,
        company_id: int,
        person_id: int,
    ) -> list[Appointment]:
        statement = (
            select(Appointment)
            .join(Slot, Appointment.slot_id == Slot.id)
            .join(
                PersonCompany,
                PersonCompany.person_id == Slot.person_id,
            )
            .where(
                PersonCompany.company_id == company_id,
                Slot.person_id == person_id,
            )
            .order_by(Appointment.day, Appointment.start_time)
        )

        return list(self.db.scalars(statement).all())

    def get_by_client(
        self,
        company_id: int,
        client_person_id: int,
        person_id: int,
    ) -> list[Appointment]:
        statement = (
            select(Appointment)
            .join(Slot, Appointment.slot_id == Slot.id)
            .join(
                PersonCompany,
                PersonCompany.person_id == Slot.person_id,
            )
            .where(
                PersonCompany.company_id == company_id,
                Slot.person_id == person_id,
                Appointment.client_person_id == client_person_id,
            )
            .order_by(Appointment.day, Appointment.start_time)
        )

        return list(self.db.scalars(statement).all())

    def update(self, appointment: Appointment) -> Appointment:
        self.db.flush()
        return appointment
