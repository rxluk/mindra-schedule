from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database.postgres import get_db

from app.repository.person_repository import PersonRepository
from app.repository.service_repository import ServiceRepository
from app.repository.availability_repository import AvailabilityRepository
from app.repository.appointment_repository import AppointmentRepository

from app.services.person_service import PersonService
from app.services.service_service import ServiceService
from app.services.availability_service import AvailabilityService
from app.services.appointment_service import AppointmentService


DatabaseSession = Annotated[Session, Depends(get_db)]


def get_person_repository(db: DatabaseSession) -> PersonRepository:
    return PersonRepository(db)


def get_service_repository(db: DatabaseSession) -> ServiceRepository:
    return ServiceRepository(db)


def get_availability_repository(db: DatabaseSession) -> AvailabilityRepository:
    return AvailabilityRepository(db)


def get_appointment_repository(db: DatabaseSession) -> AppointmentRepository:
    return AppointmentRepository(db)


PersonRepositoryDep = Annotated[PersonRepository, Depends(get_person_repository)]
ServiceRepositoryDep = Annotated[ServiceRepository, Depends(get_service_repository)]
AvailabilityRepositoryDep = Annotated[AvailabilityRepository, Depends(get_availability_repository)]
AppointmentRepositoryDep = Annotated[AppointmentRepository, Depends(get_appointment_repository)]


def get_person_service(
    db: DatabaseSession,
    person_repository: PersonRepositoryDep,
) -> PersonService:
    return PersonService(db, person_repository)


def get_service_service(
    db: DatabaseSession,
    service_repository: ServiceRepositoryDep,
    person_repository: PersonRepositoryDep,
) -> ServiceService:
    return ServiceService(db, service_repository, person_repository)


def get_availability_service(
    db: DatabaseSession,
    availability_repository: AvailabilityRepositoryDep,
    person_repository: PersonRepositoryDep,
) -> AvailabilityService:
    return AvailabilityService(db, availability_repository, person_repository)


def get_appointment_service(
    db: DatabaseSession,
    appointment_repository: AppointmentRepositoryDep,
    availability_repository: AvailabilityRepositoryDep,
    person_repository: PersonRepositoryDep,
    service_repository: ServiceRepositoryDep,
) -> AppointmentService:
    return AppointmentService(
        db,
        appointment_repository,
        availability_repository,
        person_repository,
        service_repository,
    )


PersonServiceDep = Annotated[PersonService, Depends(get_person_service)]
ServiceServiceDep = Annotated[ServiceService, Depends(get_service_service)]
AvailabilityServiceDep = Annotated[AvailabilityService, Depends(get_availability_service)]
AppointmentServiceDep = Annotated[AppointmentService, Depends(get_appointment_service)]