"""Aircraft schemas."""

from aircraft.schemas.aircraft import AircraftCreate, AircraftResponse, AircraftUpdate
from aircraft.schemas.aircraft_state import (
    AircraftStateCreate,
    AircraftStateResponse,
    AircraftStateUpdate,
)

__all__ = [
    "AircraftCreate",
    "AircraftResponse",
    "AircraftStateCreate",
    "AircraftStateResponse",
    "AircraftStateUpdate",
    "AircraftUpdate",
]
