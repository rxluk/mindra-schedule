from dataclasses import dataclass
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.database.postgres import get_db

from app.repository.company_repository import CompanyRepository
from app.repository.person_repository import PersonRepository
from app.repository.service_repository import ServiceRepository
from app.repository.availability_repository import AvailabilityRepository
from app.repository.appointment_repository import AppointmentRepository
from app.repository.role_repository import RoleRepository
from app.repository.user_repository import UserRepository

from app.services.auth_service import AuthService
from app.services.person_service import PersonService
from app.services.service_service import ServiceService
from app.services.availability_service import AvailabilityService
from app.services.appointment_service import AppointmentService


DatabaseSession = Annotated[Session, Depends(get_db)]


def get_company_repository(db: DatabaseSession) -> CompanyRepository:
    return CompanyRepository(db)


def get_person_repository(db: DatabaseSession) -> PersonRepository:
    return PersonRepository(db)


def get_service_repository(db: DatabaseSession) -> ServiceRepository:
    return ServiceRepository(db)


def get_availability_repository(db: DatabaseSession) -> AvailabilityRepository:
    return AvailabilityRepository(db)


def get_appointment_repository(db: DatabaseSession) -> AppointmentRepository:
    return AppointmentRepository(db)


def get_role_repository(db: DatabaseSession) -> RoleRepository:
    return RoleRepository(db)


def get_user_repository(db: DatabaseSession) -> UserRepository:
    return UserRepository(db)


CompanyRepositoryDep = Annotated[CompanyRepository, Depends(get_company_repository)]
PersonRepositoryDep = Annotated[PersonRepository, Depends(get_person_repository)]
ServiceRepositoryDep = Annotated[ServiceRepository, Depends(get_service_repository)]
AvailabilityRepositoryDep = Annotated[AvailabilityRepository, Depends(get_availability_repository)]
AppointmentRepositoryDep = Annotated[AppointmentRepository, Depends(get_appointment_repository)]
RoleRepositoryDep = Annotated[RoleRepository, Depends(get_role_repository)]
UserRepositoryDep = Annotated[UserRepository, Depends(get_user_repository)]


def get_auth_service(
    db: DatabaseSession,
    user_repository: UserRepositoryDep,
    role_repository: RoleRepositoryDep,
    person_repository: PersonRepositoryDep,
    company_repository: CompanyRepositoryDep,
) -> AuthService:
    return AuthService(
        db,
        user_repository,
        role_repository,
        person_repository,
        company_repository,
    )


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


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
PersonServiceDep = Annotated[PersonService, Depends(get_person_service)]
ServiceServiceDep = Annotated[ServiceService, Depends(get_service_service)]
AvailabilityServiceDep = Annotated[AvailabilityService, Depends(get_availability_service)]
AppointmentServiceDep = Annotated[AppointmentService, Depends(get_appointment_service)]


bearer_scheme = HTTPBearer()


@dataclass
class CurrentUser:
    user_id: int
    person_id: int
    company_id: int
    permissions: set[str]


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
    auth_service: AuthServiceDep,
) -> CurrentUser:
    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.InvalidTokenError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token.")

    user = auth_service.get_user(int(payload["sub"]))

    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token.")

    return CurrentUser(
        user_id=user.id,
        person_id=user.person_id,
        company_id=payload["company_id"],
        permissions=auth_service.get_permissions(user.role_id),
    )


CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]


def require_permission(permission: str):
    def check_permission(current_user: CurrentUserDep) -> CurrentUser:
        if permission not in current_user.permissions:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Permission denied.")

        return current_user

    return check_permission