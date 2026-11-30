
import logging
from datetime import date, datetime, time, timedelta

from sqlalchemy.orm import Session

from app.models.appointment import Appointment, AppointmentStatus
from app.models.available_day import Weekday
from app.repository.appointment_repository import AppointmentRepository
from app.repository.availability_repository import AvailabilityRepository
from app.repository.person_repository import PersonRepository
from app.repository.service_repository import ServiceRepository
from app.schemas.appointment import AppointmentCreate, AppointmentUpdate


logger = logging.getLogger(__name__)


class AppointmentService:
    def __init__(
        self,
        db: Session,
        appointment_repository: AppointmentRepository,
        availability_repository: AvailabilityRepository,
        person_repository: PersonRepository,
        service_repository: ServiceRepository,
    ):
        self.db = db
        self.appointment_repository = appointment_repository
        self.availability_repository = availability_repository
        self.person_repository = person_repository
        self.service_repository = service_repository

    def _validate_appointment(
        self,
        company_id: int,
        person_id: int,
        client_person_id: int,
        slot_id: int,
        service_id: int,
        day: date,
        start_time: time,
        exclude_appointment_id: int | None = None,
    ) -> time:
        professional = self.person_repository.get_by_id(
            company_id,
            person_id,
        )

        if professional is None:
            raise LookupError("Professional not found.")

        client = self.person_repository.get_by_id(
            company_id,
            client_person_id,
        )

        if client is None:
            raise LookupError("Client not found.")

        if client_person_id == person_id:
            raise ValueError("Professional cannot be their own client.")

        appointment_datetime = datetime.combine(day, start_time)
        current_datetime = datetime.now()

        if appointment_datetime < current_datetime:
            raise ValueError("Cannot schedule an appointment in the past.")

        service = self.service_repository.get_by_id(
            company_id,
            service_id,
        )

        if service is None or service.person_id != person_id:
            raise LookupError("Service not found.")

        slot = self.availability_repository.get_by_id(
            company_id,
            slot_id,
        )

        if slot is None or slot.person_id != person_id:
            raise LookupError("Availability not found.")

        if start_time < slot.start_time:
            raise ValueError("Start time is outside the availability.")

        end_datetime = (
            appointment_datetime
            + timedelta(minutes=service.duration_minutes)
        )
        end_time = end_datetime.time()

        if end_datetime.date() != day or end_time > slot.end_time:
            raise ValueError("Service does not fit within the availability.")

        weekday = list(Weekday)[day.weekday()]

        available_days = self.availability_repository.get_available_days(
            company_id,
            slot_id,
        )

        if weekday.value not in {
            available_day.day for available_day in available_days
        }:
            raise ValueError("Professional is not available on this weekday.")

        has_conflict = self.appointment_repository.has_conflict(
            company_id=company_id,
            person_id=person_id,
            day=day,
            start_time=start_time,
            end_time=end_time,
            exclude_appointment_id=exclude_appointment_id,
        )

        if has_conflict:
            raise ValueError("Appointment conflicts with another appointment.")

        return end_time

    def create(
        self,
        company_id: int,
        person_id: int,
        appointment_data: AppointmentCreate,
    ) -> Appointment:
        try:
            end_time = self._validate_appointment(
                company_id=company_id,
                person_id=person_id,
                client_person_id=appointment_data.client_person_id,
                slot_id=appointment_data.slot_id,
                service_id=appointment_data.service_id,
                day=appointment_data.day,
                start_time=appointment_data.start_time,
            )

            appointment = Appointment(
                **appointment_data.model_dump(),
                end_time=end_time,
                status=AppointmentStatus.SCHEDULED.value,
            )

            appointment = self.appointment_repository.create(appointment)

            self.db.commit()

            logger.info("Appointment %s created", appointment.id)

            return appointment

        except (LookupError, ValueError):
            self.db.rollback()
            raise

        except Exception:
            self.db.rollback()
            logger.exception("Failed to create appointment for person %s", person_id)
            raise

    def get_by_id(
        self,
        company_id: int,
        person_id: int,
        appointment_id: int,
    ) -> Appointment:
        appointment = self.appointment_repository.get_by_id(
            company_id,
            appointment_id,
        )

        if appointment is None:
            raise LookupError("Appointment not found.")

        slot = self.availability_repository.get_by_id(
            company_id,
            appointment.slot_id,
        )

        if slot is None or slot.person_id != person_id:
            raise LookupError("Appointment not found.")

        return appointment

    def get_all(
        self,
        company_id: int,
        person_id: int,
    ) -> list[Appointment]:
        return self.appointment_repository.get_by_person(
            company_id,
            person_id,
        )

    def get_by_client(
        self,
        company_id: int,
        person_id: int,
        client_person_id: int,
    ) -> list[Appointment]:
        return self.appointment_repository.get_by_client(
            company_id,
            client_person_id,
            person_id,
        )

    def update(
        self,
        company_id: int,
        person_id: int,
        appointment_id: int,
        appointment_data: AppointmentUpdate,
    ) -> Appointment:
        try:
            appointment = self.get_by_id(
                company_id,
                person_id,
                appointment_id,
            )

            if appointment.status != AppointmentStatus.SCHEDULED.value:
                raise ValueError("Only scheduled appointments can be updated.")

            end_time = self._validate_appointment(
                company_id=company_id,
                person_id=person_id,
                client_person_id=appointment.client_person_id,
                slot_id=appointment_data.slot_id,
                service_id=appointment_data.service_id,
                day=appointment_data.day,
                start_time=appointment_data.start_time,
                exclude_appointment_id=appointment_id,
            )

            for field, value in appointment_data.model_dump().items():
                setattr(appointment, field, value)

            appointment.end_time = end_time

            self.appointment_repository.update(appointment)

            self.db.commit()

            logger.info("Appointment %s rescheduled", appointment_id)

            return appointment

        except (LookupError, ValueError):
            self.db.rollback()
            raise

        except Exception:
            self.db.rollback()
            logger.exception("Failed to update appointment %s", appointment_id)
            raise

    def _change_status(
        self,
        company_id: int,
        person_id: int,
        appointment_id: int,
        status: AppointmentStatus,
    ) -> Appointment:
        try:
            appointment = self.get_by_id(
                company_id,
                person_id,
                appointment_id,
            )

            if appointment.status != AppointmentStatus.SCHEDULED.value:
                raise ValueError("Only scheduled appointments can change status.")

            appointment.status = status.value

            self.appointment_repository.update(appointment)

            self.db.commit()

            logger.info("Appointment %s marked as %s", appointment_id, status.value)

            return appointment

        except (LookupError, ValueError):
            self.db.rollback()
            raise

        except Exception:
            self.db.rollback()
            logger.exception("Failed to change status of appointment %s", appointment_id)
            raise

    def cancel(
        self,
        company_id: int,
        person_id: int,
        appointment_id: int,
    ) -> Appointment:
        return self._change_status(
            company_id,
            person_id,
            appointment_id,
            AppointmentStatus.CANCELLED,
        )

    def complete(
        self,
        company_id: int,
        person_id: int,
        appointment_id: int,
    ) -> Appointment:
        return self._change_status(
            company_id,
            person_id,
            appointment_id,
            AppointmentStatus.COMPLETED,
        )

    def mark_no_show(
        self,
        company_id: int,
        person_id: int,
        appointment_id: int,
    ) -> Appointment:
        return self._change_status(
            company_id,
            person_id,
            appointment_id,
            AppointmentStatus.NO_SHOW,
        )
