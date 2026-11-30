from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import CurrentUser, PersonServiceDep, require_permission
from app.schemas.person import PersonCreate, PersonResponse, PersonUpdate


router = APIRouter(prefix="/persons", tags=["Persons"])


@router.post("", response_model=PersonResponse, status_code=status.HTTP_201_CREATED)
def create_person(
    data: PersonCreate,
    person_service: PersonServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("person:create"))],
):
    try:
        return person_service.create(current_user.company_id, data)
    except ValueError as error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(error))


@router.get("", response_model=list[PersonResponse])
def list_persons(
    person_service: PersonServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("person:read"))],
):
    return person_service.get_all(current_user.company_id)


@router.get("/{person_id}", response_model=PersonResponse)
def get_person(
    person_id: int,
    person_service: PersonServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("person:read"))],
):
    try:
        return person_service.get_by_id(current_user.company_id, person_id)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))


@router.put("/{person_id}", response_model=PersonResponse)
def update_person(
    person_id: int,
    data: PersonUpdate,
    person_service: PersonServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("person:update"))],
):
    try:
        return person_service.update(current_user.company_id, person_id, data)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))
    except ValueError as error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(error))
