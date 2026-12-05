"""Aircraft telemetry schemas."""

from aircraft_telemetry.schemas.aircraft_telemetry import (
    AircraftTelemetryBase,
    AircraftTelemetryCreate,
    AircraftTelemetryResponse,
    AircraftTelemetryUpdate,
)
from aircraft_telemetry.schemas.aircraft_position import (
    AircraftPosition
)

__all__ = [
    "AircraftTelemetryBase",
    "AircraftTelemetryCreate",
    "AircraftTelemetryResponse",
    "AircraftTelemetryUpdate",
    "AircraftPosition",
]
