from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import CurrentUser, ServiceServiceDep, require_permission
from app.schemas.service import ServiceCreate, ServiceResponse, ServiceUpdate


router = APIRouter(prefix="/services", tags=["Services"])


@router.post("", response_model=ServiceResponse, status_code=status.HTTP_201_CREATED)
def create_service(
    data: ServiceCreate,
    service_service: ServiceServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("service:create"))],
):
    try:
        return service_service.create(current_user.company_id, current_user.person_id, data)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))


@router.get("", response_model=list[ServiceResponse])
def list_services(
    service_service: ServiceServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("service:read"))],
):
    return service_service.get_all(current_user.company_id, current_user.person_id)


@router.get("/{service_id}", response_model=ServiceResponse)
def get_service(
    service_id: int,
    service_service: ServiceServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("service:read"))],
):
    try:
        return service_service.get_by_id(current_user.company_id, current_user.person_id, service_id)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))


@router.put("/{service_id}", response_model=ServiceResponse)
def update_service(
    service_id: int,
    data: ServiceUpdate,
    service_service: ServiceServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("service:update"))],
):
    try:
        return service_service.update(current_user.company_id, current_user.person_id, service_id, data)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_service(
    service_id: int,
    service_service: ServiceServiceDep,
    current_user: Annotated[CurrentUser, Depends(require_permission("service:delete"))],
):
    try:
        service_service.delete(current_user.company_id, current_user.person_id, service_id)
    except LookupError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error))
