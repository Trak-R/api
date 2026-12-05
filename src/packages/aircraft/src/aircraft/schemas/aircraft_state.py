"""Aircraft state request and response schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel


class AircraftStateBase(BaseModel):
    """Fields shared by create, update, and response payloads."""

    aircraft_id: int
    position_updated_at: Optional[datetime] = None
    velocity_updated_at: Optional[datetime] = None
    callsign: Optional[str] = Field(default=None, max_length=8)
    altitude: Optional[float] = None
    ground_speed: Optional[float] = None
    track: Optional[float] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    vertical_rate: Optional[float] = None

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    @field_validator("callsign", mode="before")
    @classmethod
    def blank_callsign_to_none(cls, value: object) -> object:
        if not isinstance(value, str):
            return value
        stripped = value.strip()
        return stripped or None


class AircraftStateCreate(AircraftStateBase):
    """State required to record an aircraft snapshot."""


class AircraftStateUpdate(AircraftStateBase):
    """Partial state update. Omitted fields are left unchanged."""

    aircraft_id: Optional[int] = None


class AircraftStateResponse(AircraftStateBase):
    """Stored aircraft state."""

    id: Optional[int] = None

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )
