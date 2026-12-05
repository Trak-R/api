"""Viewport schemas for the live aircraft position stream."""

import uuid
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic.alias_generators import to_camel


class Viewport(BaseModel):
    """Inclusive latitude/longitude box.

    A box that crosses the antimeridian has ``min_longitude`` greater than
    ``max_longitude`` (for example 170 to -170).
    """

    min_latitude: float = Field(ge=-90, le=90)
    max_latitude: float = Field(ge=-90, le=90)
    min_longitude: float = Field(ge=-180, le=180)
    max_longitude: float = Field(ge=-180, le=180)

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        frozen=True,
    )

    def contains(self, latitude: float, longitude: float) -> bool:
        if not self.min_latitude <= latitude <= self.max_latitude:
            return False
        if self.min_longitude <= self.max_longitude:
            return self.min_longitude <= longitude <= self.max_longitude
        return longitude >= self.min_longitude or longitude <= self.max_longitude


class ViewportQuery(BaseModel):
    """Optional bounding box supplied on the stream URL.

    Omit every edge to receive all aircraft. Set all four to limit the
    stream. ``min_longitude`` greater than ``max_longitude`` crosses the
    antimeridian.
    """

    min_latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    max_latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    min_longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    max_longitude: Optional[float] = Field(default=None, ge=-180, le=180)

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    @model_validator(mode="after")
    def bounds_are_complete(self) -> "ViewportQuery":
        min_latitude = self.min_latitude
        max_latitude = self.max_latitude
        min_longitude = self.min_longitude
        max_longitude = self.max_longitude
        if (
            min_latitude is None
            and max_latitude is None
            and min_longitude is None
            and max_longitude is None
        ):
            return self
        if (
            min_latitude is None
            or max_latitude is None
            or min_longitude is None
            or max_longitude is None
        ):
            raise ValueError(
                "minLatitude, maxLatitude, minLongitude, and maxLongitude "
                "must be set together"
            )
        if min_latitude > max_latitude:
            raise ValueError("minLatitude must be less than or equal to maxLatitude")
        return self

    def to_viewport(self) -> Viewport | None:
        if (
            self.min_latitude is None
            or self.max_latitude is None
            or self.min_longitude is None
            or self.max_longitude is None
        ):
            return None
        return Viewport(
            min_latitude=self.min_latitude,
            max_latitude=self.max_latitude,
            min_longitude=self.min_longitude,
            max_longitude=self.max_longitude,
        )


class ViewportUpdate(BaseModel):
    """New bounding box for an open position stream."""

    subscription_id: uuid.UUID
    min_latitude: float = Field(ge=-90, le=90)
    max_latitude: float = Field(ge=-90, le=90)
    min_longitude: float = Field(ge=-180, le=180)
    max_longitude: float = Field(ge=-180, le=180)

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    @model_validator(mode="after")
    def latitude_order(self) -> "ViewportUpdate":
        if self.min_latitude > self.max_latitude:
            raise ValueError("minLatitude must be less than or equal to maxLatitude")
        return self

    def to_viewport(self) -> Viewport:
        return Viewport(
            min_latitude=self.min_latitude,
            max_latitude=self.max_latitude,
            min_longitude=self.min_longitude,
            max_longitude=self.max_longitude,
        )
