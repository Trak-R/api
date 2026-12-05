"""Aircraft service."""
import datetime
from turtle import pos
from querymate.core.querymate import Querymate
from sqlalchemy.exc import IntegrityError

from aircraft.models import AircraftState
from aircraft.models.aircraft import Aircraft
from aircraft.repository.aircraft import AircraftRepository
from aircraft.services.aircraft_state import AircraftStateService
from aircraft_telemetry.models import AircraftTelemetry
from trakr_core.exceptions import AlreadyExistsError
from trakr_core.services.base import BaseService


class AircraftService(BaseService[Aircraft]):
    def __init__(self, state_service: AircraftStateService | None = None):
        super().__init__(Aircraft)
        self.repository = AircraftRepository()
        self.state_service = state_service or AircraftStateService()

    async def push_state_snapshot(self, telemetry: AircraftTelemetry) -> AircraftState:
        aircraft_find = await self.list(
            Querymate(
                filter={"address": telemetry.address}
            )
        )
        if not aircraft_find or len(aircraft_find) == 0:
            aircraft = await self.create(
                Aircraft(
                    address=telemetry.address
                )
            )
        else:
            aircraft = aircraft_find[0]

        state_snapshots = await self.state_service.list(
            Querymate(
                filter={"aircraft_id": aircraft.id},
                sort=["-position_updated_at"],
                limit=1
            )
        )
        if not state_snapshots or len(state_snapshots) == 0:
            state_snapshot = await self.state_service.create(
                AircraftState(
                    aircraft_id=aircraft.id,
                    position_updated_at=datetime.datetime.now(),
                    latitude=telemetry.latitude,
                    longitude=telemetry.longitude,
                    altitude=telemetry.altitude,
                )
            )
        else:
            state_snapshot = await self.state_service.update(
                state_snapshots[0].id,
                AircraftState(
                    aircraft_id=aircraft.id,
                    latitude=telemetry.latitude,
                    longitude=telemetry.longitude,
                    altitude=telemetry.altitude,
                )
            )
        
        return state_snapshots[0]

    async def create(self, obj_in: Aircraft | dict) -> Aircraft:
        try:
            return await super().create(obj_in)
        except IntegrityError as exc:
            address = (
                obj_in.address
                if isinstance(obj_in, Aircraft)
                else obj_in.get("address")
            )
            raise AlreadyExistsError("Aircraft", "address", str(address)) from exc
