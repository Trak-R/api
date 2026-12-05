"""Schema tests for aircraft state records."""

from datetime import datetime

import pytest
from pydantic import ValidationError

from aircraft.models.aircraft_state import AircraftState
from aircraft.schemas.aircraft_state import (
    AircraftStateCreate,
    AircraftStateResponse,
    AircraftStateUpdate,
)


SAMPLE = {
    "aircraftId": 12,
    "altitude": 31839,
    "callsign": "UAL123",
    "groundSpeed": 450.5,
    "latitude": 40.7,
    "longitude": -74.0,
    "positionUpdatedAt": "2026-11-15T23:57:19.363",
    "track": 270,
    "velocityUpdatedAt": "2026-11-15T23:57:20.100",
    "verticalRate": -64,
}


def test_aircraft_id_references_aircraft():
    foreign_keys = list(AircraftState.__table__.c.aircraft_id.foreign_keys)

    assert len(foreign_keys) == 1
    assert foreign_keys[0].column.table.name == "aircraft"
    assert foreign_keys[0].column.name == "id"


def test_sample_record_parses():
    record = AircraftStateCreate.model_validate(SAMPLE)

    assert record.aircraft_id == 12
    assert record.position_updated_at == datetime(2026, 11, 15, 23, 57, 19, 363000)
    assert record.velocity_updated_at == datetime(2026, 11, 15, 23, 57, 20, 100000)
    assert record.altitude == 31839
    assert record.callsign == "UAL123"
    assert record.ground_speed == 450.5
    assert record.track == 270
    assert record.latitude == 40.7
    assert record.longitude == -74.0
    assert record.vertical_rate == -64


def test_explicit_zero_is_kept():
    record = AircraftStateCreate.model_validate(
        {
            "aircraftId": 12,
            "altitude": 0,
            "latitude": 0,
            "longitude": 0,
            "verticalRate": 0,
        }
    )

    assert record.aircraft_id == 12
    assert record.altitude == 0
    assert record.latitude == 0
    assert record.longitude == 0
    assert record.vertical_rate == 0
    assert record.callsign is None
    assert record.position_updated_at is None
    assert record.velocity_updated_at is None


@pytest.mark.parametrize(
    "payload",
    [
        {**SAMPLE, "aircraftId": "102B04"},
        {"altitude": 1000},
    ],
)
def test_invalid_record_is_rejected(payload):
    with pytest.raises(ValidationError):
        AircraftStateCreate.model_validate(payload)


def test_update_can_omit_create_required_fields():
    record = AircraftStateUpdate.model_validate({"altitude": 0, "callsign": " "})

    assert record.aircraft_id is None
    assert record.altitude == 0
    assert record.callsign is None
    assert record.model_dump(exclude_unset=True) == {"altitude": 0, "callsign": None}


def test_update_accepts_aircraft_id():
    record = AircraftStateUpdate.model_validate({"aircraftId": 4})

    assert record.aircraft_id == 4


def test_response_reads_attributes():
    class Row:
        id = 7
        aircraft_id = 12
        position_updated_at = None
        velocity_updated_at = None
        callsign = None
        altitude = 31839
        ground_speed = None
        track = None
        latitude = None
        longitude = None
        vertical_rate = None

    record = AircraftStateResponse.model_validate(Row())

    assert record.id == 7
    assert record.aircraft_id == 12
    assert record.altitude == 31839
