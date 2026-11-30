from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import AppointmentServiceDep, CurrentUser, require_permission
from app.schemas.appointment import AppointmentCreate, AppointmentResponse, AppointmentUpdate


router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.post("", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
def create_appointment(
    data: AppointmentCreate,
    appointment_service: AppointmentServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("appointment:create"))],
):
    try:
        return appointment_service.create(current_user.company_id, current_user.person_id, data)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))
    except ValueError as error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(error))


@router.get("", response_model=list[AppointmentResponse])
def list_appointments(
    appointment_service: AppointmentServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("appointment:read"))],
    client_person_id: int | None = None,
):
    if client_person_id is not None:
        return appointment_service.get_by_client(current_user.company_id, current_user.person_id, client_person_id)

    return appointment_service.get_all(current_user.company_id, current_user.person_id)


@router.get("/{appointment_id}", response_model=AppointmentResponse)
def get_appointment(
    appointment_id: int,
    appointment_service: AppointmentServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("appointment:read"))],
):
    try:
        return appointment_service.get_by_id(current_user.company_id, current_user.person_id, appointment_id)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))


@router.put("/{appointment_id}", response_model=AppointmentResponse)
def update_appointment(
    appointment_id: int,
    data: AppointmentUpdate,
    appointment_service: AppointmentServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("appointment:update"))],
):
    try:
        return appointment_service.update(current_user.company_id, current_user.person_id, appointment_id, data)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))
    except ValueError as error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(error))


@router.patch("/{appointment_id}/cancel", response_model=AppointmentResponse)
def cancel_appointment(
    appointment_id: int,
    appointment_service: AppointmentServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("appointment:cancel"))],
):
    try:
        return appointment_service.cancel(current_user.company_id, current_user.person_id, appointment_id)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))
    except ValueError as error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(error))


@router.patch("/{appointment_id}/complete", response_model=AppointmentResponse)
def complete_appointment(
    appointment_id: int,
    appointment_service: AppointmentServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("appointment:complete"))],
):
    try:
        return appointment_service.complete(current_user.company_id, current_user.person_id, appointment_id)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))
    except ValueError as error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(error))


@router.patch("/{appointment_id}/no-show", response_model=AppointmentResponse)
def mark_appointment_no_show(
    appointment_id: int,
    appointment_service: AppointmentServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("appointment:no_show"))],
):
    try:
        return appointment_service.mark_no_show(current_user.company_id, current_user.person_id, appointment_id)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))
    except ValueError as error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(error))
