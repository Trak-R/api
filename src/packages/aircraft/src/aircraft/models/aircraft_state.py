"""Aircraft state table."""

from datetime import datetime
from typing import Optional

from pydantic import ConfigDict
from pydantic.alias_generators import to_camel
from sqlalchemy import Column, DateTime
from sqlmodel import Field, Relationship, func

from aircraft.models.aircraft import Aircraft
from trakr_core.models.base import BaseModel


class AircraftState(BaseModel, table=True):
    """Stores a state snapshot for an aircraft."""

    __tablename__ = "aircraft_state"

    id: int = Field(default=None, primary_key=True)
    aircraft_id: int = Field(foreign_key="aircraft.id", index=True)
    aircraft: Optional[Aircraft] = Relationship()
    position_updated_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )
    velocity_updated_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )
    callsign: Optional[str] = Field(default=None, max_length=8)
    altitude: Optional[float] = None
    ground_speed: Optional[float] = None
    track: Optional[float] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    vertical_rate: Optional[float] = None
    last_seen_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            nullable=False,
        ),
    )

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )
