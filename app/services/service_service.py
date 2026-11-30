import logging

from sqlalchemy.orm import Session

from app.models.service import Service
from app.repository.person_repository import PersonRepository
from app.repository.service_repository import ServiceRepository
from app.schemas.service import ServiceCreate, ServiceUpdate


logger = logging.getLogger(__name__)


class ServiceService:
    def __init__(
        self,
        db: Session,
        service_repository: ServiceRepository,
        person_repository: PersonRepository,
    ):
        self.db = db
        self.service_repository = service_repository
        self.person_repository = person_repository

    def create(
        self,
        company_id: int,
        person_id: int,
        service_data: ServiceCreate,
    ) -> Service:
        try:
            person = self.person_repository.get_by_id(
                company_id,
                person_id,
            )

            if person is None:
                raise LookupError("Professional not found.")

            service = Service(
                person_id=person_id,
                **service_data.model_dump(),
            )

            service = self.service_repository.create(service)

            self.db.commit()
            return service

        except (LookupError, ValueError):
            self.db.rollback()
            raise

        except Exception:
            self.db.rollback()
            logger.exception("Failed to create service for person %s", person_id)
            raise

    def get_by_id(
        self,
        company_id: int,
        person_id: int,
        service_id: int,
    ) -> Service:
        service = self.service_repository.get_by_id(
            company_id,
            service_id,
        )

        if service is None or service.person_id != person_id:
            raise LookupError("Service not found.")

        return service

    def get_all(
        self,
        company_id: int,
        person_id: int,
    ) -> list[Service]:
        return self.service_repository.get_by_person(
            company_id,
            person_id,
        )

    def update(
        self,
        company_id: int,
        person_id: int,
        service_id: int,
        service_data: ServiceUpdate,
    ) -> Service:
        try:
            service = self.get_by_id(
                company_id,
                person_id,
                service_id,
            )

            for field, value in service_data.model_dump().items():
                setattr(service, field, value)

            self.service_repository.update(service)

            self.db.commit()
            return service

        except (LookupError, ValueError):
            self.db.rollback()
            raise

        except Exception:
            self.db.rollback()
            logger.exception("Failed to update service %s", service_id)
            raise

    def delete(
        self,
        company_id: int,
        person_id: int,
        service_id: int,
    ) -> None:
        try:
            service = self.get_by_id(
                company_id,
                person_id,
                service_id,
            )

            self.service_repository.delete(service)

            self.db.commit()

            logger.info("Service %s deleted", service_id)

        except (LookupError, ValueError):
            self.db.rollback()
            raise

        except Exception:
            self.db.rollback()
            logger.exception("Failed to delete service %s", service_id)
            raise
