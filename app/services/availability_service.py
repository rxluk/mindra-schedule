
import logging

from sqlalchemy.orm import Session

from app.models.available_day import AvailableDay
from app.models.slot import Slot
from app.repository.availability_repository import AvailabilityRepository
from app.repository.person_repository import PersonRepository
from app.schemas.availability import (
    SlotCreate,
    SlotDayResponse,
    SlotResponse,
    SlotUpdate,
)


logger = logging.getLogger(__name__)


class AvailabilityService:
    def __init__(
        self,
        db: Session,
        availability_repository: AvailabilityRepository,
        person_repository: PersonRepository,
    ):
        self.db = db
        self.availability_repository = availability_repository
        self.person_repository = person_repository

    def _build_response(
        self,
        company_id: int,
        slot: Slot,
    ) -> SlotResponse:
        available_days = self.availability_repository.get_available_days(
            company_id,
            slot.id,
        )

        return SlotResponse(
            id=slot.id,
            person_id=slot.person_id,
            start_time=slot.start_time,
            end_time=slot.end_time,
            available_days=[
                SlotDayResponse.model_validate(day)
                for day in available_days
            ],
        )

    def _get_slot(
        self,
        company_id: int,
        person_id: int,
        slot_id: int,
    ) -> Slot:
        slot = self.availability_repository.get_by_id(
            company_id,
            slot_id,
        )

        if slot is None or slot.person_id != person_id:
            raise LookupError("Availability not found.")

        return slot

    def create(
        self,
        company_id: int,
        person_id: int,
        slot_data: SlotCreate,
    ) -> SlotResponse:
        try:
            person = self.person_repository.get_by_id(
                company_id,
                person_id,
            )

            if person is None:
                raise LookupError("Professional not found.")

            if slot_data.end_time <= slot_data.start_time:
                raise ValueError("End time must be after start time.")

            requested_days = [
                day.value for day in slot_data.days
            ]

            has_overlap = self.availability_repository.has_overlap(
                company_id=company_id,
                person_id=person_id,
                start_time=slot_data.start_time,
                end_time=slot_data.end_time,
                days=requested_days,
            )

            if has_overlap:
                raise ValueError(
                    "Availability overlaps with an existing slot."
                )

            slot = Slot(
                person_id=person_id,
                start_time=slot_data.start_time,
                end_time=slot_data.end_time,
            )

            slot = self.availability_repository.create(slot)

            for day in slot_data.days:
                available_day = AvailableDay(
                    slot_id=slot.id,
                    day=day.value,
                )

                self.availability_repository.create_available_day(
                    available_day
                )

            response = self._build_response(company_id, slot)

            self.db.commit()

            return response

        except (LookupError, ValueError):
            self.db.rollback()
            raise

        except Exception:
            self.db.rollback()
            logger.exception("Failed to create slot for person %s", person_id)
            raise

    def get_by_id(
        self,
        company_id: int,
        person_id: int,
        slot_id: int,
    ) -> SlotResponse:
        slot = self._get_slot(
            company_id,
            person_id,
            slot_id,
        )

        return self._build_response(company_id, slot)

    def get_all(
        self,
        company_id: int,
        person_id: int,
    ) -> list[SlotResponse]:
        slots = self.availability_repository.get_by_person(
            company_id,
            person_id,
        )

        return [
            self._build_response(company_id, slot)
            for slot in slots
        ]

    def update(
        self,
        company_id: int,
        person_id: int,
        slot_id: int,
        slot_data: SlotUpdate,
    ) -> SlotResponse:
        try:
            slot = self._get_slot(
                company_id,
                person_id,
                slot_id,
            )

            if slot_data.end_time <= slot_data.start_time:
                raise ValueError("End time must be after start time.")

            requested_days = {
                day.value for day in slot_data.days
            }

            has_overlap = self.availability_repository.has_overlap(
                company_id=company_id,
                person_id=person_id,
                start_time=slot_data.start_time,
                end_time=slot_data.end_time,
                days=list(requested_days),
                exclude_slot_id=slot_id,
            )

            if has_overlap:
                raise ValueError(
                    "Availability overlaps with an existing slot."
                )

            existing_days = self.availability_repository.get_available_days(
                company_id,
                slot_id,
            )

            existing_days_by_value = {
                available_day.day: available_day
                for available_day in existing_days
            }

            for day in existing_days:
                if day.day not in requested_days:
                    self.availability_repository.delete_available_day(day)

            for day in requested_days:
                if day not in existing_days_by_value:
                    self.availability_repository.create_available_day(
                        AvailableDay(
                            slot_id=slot.id,
                            day=day,
                        )
                    )

            slot.start_time = slot_data.start_time
            slot.end_time = slot_data.end_time

            self.availability_repository.update(slot)

            response = self._build_response(company_id, slot)

            self.db.commit()

            return response

        except (LookupError, ValueError):
            self.db.rollback()
            raise

        except Exception:
            self.db.rollback()
            logger.exception("Failed to update slot %s", slot_id)
            raise

    def delete(
        self,
        company_id: int,
        person_id: int,
        slot_id: int,
    ) -> None:
        try:
            slot = self._get_slot(
                company_id,
                person_id,
                slot_id,
            )

            if self.availability_repository.has_appointments(slot_id):
                raise ValueError(
                    "Cannot delete availability with existing appointments."
                )

            available_days = self.availability_repository.get_available_days(
                company_id,
                slot_id,
            )

            for day in available_days:
                self.availability_repository.delete_available_day(day)

            self.availability_repository.delete(slot)

            self.db.commit()

            logger.info("Slot %s deleted", slot_id)

        except (LookupError, ValueError):
            self.db.rollback()
            raise

        except Exception:
            self.db.rollback()
            logger.exception("Failed to delete slot %s", slot_id)
            raise
