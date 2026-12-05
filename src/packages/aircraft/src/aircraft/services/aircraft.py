"""Aircraft service."""
import datetime
from typing import Any

from querymate.core.querymate import Querymate
from sqlalchemy.exc import IntegrityError

from aircraft.models import AircraftState
from aircraft.models.aircraft import Aircraft
from aircraft.repository.aircraft import AircraftRepository
from aircraft.services.aircraft_state import AircraftStateService
from aircraft_telemetry.models import AircraftTelemetry
from trakr_core.exceptions import AlreadyExistsError
from trakr_core.services.base import BaseService

_SCALAR_FIELDS = ("callsign", "altitude")
_VELOCITY_FIELDS = ("ground_speed", "track", "vertical_rate")


def _snapshot_updates(telemetry: AircraftTelemetry) -> dict[str, Any]:
    """Non-null state fields from a telemetry message.

    Latitude and longitude are written only when both are present, which
    also stamps position_updated_at. Each velocity field is written on its
    own when present, and velocity_updated_at is stamped if any of them is.
    """
    updates: dict[str, Any] = {}
    now = datetime.datetime.now(datetime.timezone.utc)

    for name in _SCALAR_FIELDS:
        value = getattr(telemetry, name)
        if value is not None:
            updates[name] = value

    if telemetry.latitude is not None and telemetry.longitude is not None:
        updates["latitude"] = telemetry.latitude
        updates["longitude"] = telemetry.longitude
        updates["position_updated_at"] = now

    wrote_velocity = False
    for name in _VELOCITY_FIELDS:
        value = getattr(telemetry, name)
        if value is not None:
            updates[name] = value
            wrote_velocity = True
    if wrote_velocity:
        updates["velocity_updated_at"] = now

    updates["last_seen_at"] = now

    return updates


class AircraftService(BaseService[Aircraft]):
    def __init__(self, state_service: AircraftStateService | None = None):
        super().__init__(Aircraft)
        self.repository = AircraftRepository()
        self.state_service = state_service or AircraftStateService()

    async def push_state_snapshot(self, telemetry: AircraftTelemetry) -> AircraftState:
        aircraft_find = await self.query_raw(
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

        state_snapshots = await self.state_service.query_raw(
            Querymate(
                filter={"aircraft_id": aircraft.id},
                sort=["-position_updated_at"],
                limit=1
            )
        )
        updates = _snapshot_updates(telemetry)
        if not state_snapshots:
            state_snapshot = await self.state_service.create(
                AircraftState(aircraft_id=aircraft.id, **updates)
            )
        elif updates:
            state_snapshot = await self.state_service.update(
                state_snapshots[0].id,
                updates,
            )
        else:
            state_snapshot = state_snapshots[0]

        return state_snapshot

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
