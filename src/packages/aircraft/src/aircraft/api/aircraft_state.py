"""Aircraft state API routes."""

from typing import Any

from fastapi import APIRouter, Depends, status
from querymate import PaginatedResponse, Querymate

from aircraft.models.aircraft_state import AircraftState
from aircraft.schemas.aircraft_state import (
    AircraftStateCreate,
    AircraftStateResponse,
    AircraftStateUpdate,
)
from aircraft.services.aircraft_state import AircraftStateService
from identity.dependencies import authorization
from identity.models.user import User
from trakr_core.exceptions import ERROR_RESPONSES
from trakr_core.schemas.responses import ListResponse

router = APIRouter(prefix="/state", tags=["Aircraft"])


def get_aircraft_state_service() -> AircraftStateService:
    return AircraftStateService()


@router.get(
    "",
    response_model=ListResponse[AircraftStateResponse],
    responses=ERROR_RESPONSES,
    summary="List aircraft state",
)
async def list_aircraft_state(
    query: Querymate = Depends(Querymate.fastapi_dependency),
    service: AircraftStateService = Depends(get_aircraft_state_service),
    current_user: User = Depends(authorization()),
) -> PaginatedResponse[dict[str, Any]]:
    return await service.list(query)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=AircraftStateResponse,
    responses=ERROR_RESPONSES,
    summary="Create an aircraft state record",
)
async def create_aircraft_state(
    body: AircraftStateCreate,
    service: AircraftStateService = Depends(get_aircraft_state_service),
    current_user: User = Depends(authorization()),
) -> AircraftState:
    return await service.create(AircraftState(**body.model_dump()))


@router.get(
    "/{id}",
    response_model=AircraftStateResponse,
    responses=ERROR_RESPONSES,
    summary="Get an aircraft state record",
)
async def get_aircraft_state(
    id: int,
    service: AircraftStateService = Depends(get_aircraft_state_service),
    current_user: User = Depends(authorization()),
) -> AircraftState:
    return await service.get(id)


@router.patch(
    "/{id}",
    response_model=AircraftStateResponse,
    responses=ERROR_RESPONSES,
    summary="Update an aircraft state record",
)
async def update_aircraft_state(
    id: int,
    body: AircraftStateUpdate,
    service: AircraftStateService = Depends(get_aircraft_state_service),
    current_user: User = Depends(authorization()),
) -> AircraftState:
    return await service.update(id, body.model_dump(exclude_unset=True))


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=ERROR_RESPONSES,
    summary="Delete an aircraft state record",
)
async def delete_aircraft_state(
    id: int,
    service: AircraftStateService = Depends(get_aircraft_state_service),
    current_user: User = Depends(authorization()),
) -> None:
    await service.delete(id)
