from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import AvailabilityServiceDep, CurrentUser, require_permission
from app.schemas.availability import SlotCreate, SlotResponse, SlotUpdate


router = APIRouter(prefix="/availability", tags=["Availability"])


@router.post("", response_model=SlotResponse, status_code=status.HTTP_201_CREATED)
def create_availability(
    data: SlotCreate,
    availability_service: AvailabilityServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("availability:create"))],
):
    try:
        return availability_service.create(current_user.company_id, current_user.person_id, data)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))
    except ValueError as error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(error))


@router.get("", response_model=list[SlotResponse])
def list_availability(
    availability_service: AvailabilityServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("availability:read"))],
):
    return availability_service.get_all(current_user.company_id, current_user.person_id)


@router.get("/{slot_id}", response_model=SlotResponse)
def get_availability(
    slot_id: int,
    availability_service: AvailabilityServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("availability:read"))],
):
    try:
        return availability_service.get_by_id(current_user.company_id, current_user.person_id, slot_id)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))


@router.put("/{slot_id}", response_model=SlotResponse)
def update_availability(
    slot_id: int,
    data: SlotUpdate,
    availability_service: AvailabilityServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("availability:update"))],
):
    try:
        return availability_service.update(current_user.company_id, current_user.person_id, slot_id, data)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))
    except ValueError as error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(error))


@router.delete("/{slot_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_availability(
    slot_id: int,
    availability_service: AvailabilityServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("availability:delete"))],
):
    try:
        availability_service.delete(current_user.company_id, current_user.person_id, slot_id)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))
    except ValueError as error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(error))
