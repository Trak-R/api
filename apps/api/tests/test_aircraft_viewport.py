"""Viewport filtering for the live aircraft position stream."""

import json
import uuid

import pytest
from aircraft.models import AircraftState
from pydantic import ValidationError

from trakr_api.api import positions
from trakr_api.realtime.broadcaster import EventBroadcaster
from trakr_api.schemas.viewport import Viewport, ViewportQuery, ViewportUpdate
from trakr_api.subscribers import aircraft_state as aircraft_state_subscriber
from trakr_core.exceptions import NotFoundError


def test_box_includes_edges_and_excludes_outside():
    box = Viewport(
        min_latitude=40.0,
        max_latitude=41.0,
        min_longitude=-75.0,
        max_longitude=-73.0,
    )

    assert box.contains(40.0, -75.0)
    assert box.contains(41.0, -73.0)
    assert not box.contains(39.9, -74.0)
    assert not box.contains(40.5, -72.0)


def test_box_can_cross_the_antimeridian():
    box = Viewport(
        min_latitude=-10.0,
        max_latitude=10.0,
        min_longitude=170.0,
        max_longitude=-170.0,
    )

    assert box.contains(0.0, 175.0)
    assert box.contains(0.0, -175.0)
    assert not box.contains(0.0, 0.0)
    assert not box.contains(11.0, 175.0)


def test_incomplete_or_inverted_bounds_are_rejected():
    with pytest.raises(ValidationError):
        ViewportQuery.model_validate({"minLatitude": 1})

    with pytest.raises(ValidationError):
        ViewportQuery.model_validate(
            {
                "minLatitude": 2,
                "maxLatitude": 1,
                "minLongitude": 0,
                "maxLongitude": 1,
            }
        )


def test_empty_query_means_no_viewport():
    assert ViewportQuery().to_viewport() is None


@pytest.mark.asyncio
async def test_viewport_client_receives_only_aircraft_inside_the_box():
    broadcaster = EventBroadcaster()
    inside = broadcaster.subscribe(
        "inside",
        Viewport(
            min_latitude=40.0,
            max_latitude=41.0,
            min_longitude=-75.0,
            max_longitude=-73.0,
        ),
    )
    everywhere = broadcaster.subscribe("everywhere")

    await broadcaster.broadcast(
        "aircraft.state",
        {"latitude": 40.7, "longitude": -74.0},
        position=(40.7, -74.0),
    )
    await broadcaster.broadcast(
        "aircraft.state",
        {"latitude": 51.5, "longitude": -0.1},
        position=(51.5, -0.1),
    )
    await broadcaster.broadcast(
        "aircraft.state",
        {"callsign": "N123"},
        position=None,
    )

    payload = json.loads(inside.get_nowait().split("data: ", 1)[1])
    assert payload["latitude"] == 40.7
    assert inside.empty()

    everywhere_payloads = [
        json.loads(everywhere.get_nowait().split("data: ", 1)[1]) for _ in range(3)
    ]
    assert [payload.get("latitude") for payload in everywhere_payloads] == [
        40.7,
        51.5,
        None,
    ]


@pytest.mark.asyncio
async def test_set_viewport_moves_the_box():
    broadcaster = EventBroadcaster()
    queue = broadcaster.subscribe(
        "map",
        Viewport(
            min_latitude=0,
            max_latitude=1,
            min_longitude=0,
            max_longitude=1,
        ),
    )

    await broadcaster.broadcast("aircraft.state", {"id": 1}, position=(10.0, 10.0))
    assert queue.empty()

    assert broadcaster.set_viewport(
        "map",
        Viewport(
            min_latitude=9,
            max_latitude=11,
            min_longitude=9,
            max_longitude=11,
        ),
    )
    await broadcaster.broadcast("aircraft.state", {"id": 1}, position=(10.0, 10.0))
    assert json.loads(queue.get_nowait().split("data: ", 1)[1])["id"] == 1
    assert not broadcaster.set_viewport(
        "missing",
        Viewport(
            min_latitude=0,
            max_latitude=1,
            min_longitude=0,
            max_longitude=1,
        ),
    )


@pytest.mark.asyncio
async def test_stream_filters_until_the_viewport_is_updated(monkeypatch):
    fresh = EventBroadcaster()
    monkeypatch.setattr(positions, "broadcaster", fresh)
    monkeypatch.setattr(aircraft_state_subscriber, "broadcaster", fresh)

    response = await positions.stream_positions(
        ViewportQuery(
            min_latitude=40.0,
            max_latitude=41.0,
            min_longitude=-75.0,
            max_longitude=-73.0,
        ),
        current_user=None,  # type: ignore[arg-type]
    )
    events = response.body_iterator
    try:
        opened = await events.__anext__()
        subscription_id = json.loads(opened.split("data: ", 1)[1])["subscriptionId"]

        await aircraft_state_subscriber.send_aircraft_state(
            AircraftState(
                aircraft_id=1,
                latitude=40.7,
                longitude=-74.0,
                callsign="INSIDE",
            )
        )
        await aircraft_state_subscriber.send_aircraft_state(
            AircraftState(
                aircraft_id=2,
                latitude=51.5,
                longitude=-0.1,
                callsign="OUTSIDE",
            )
        )

        inside = json.loads((await events.__anext__()).split("data: ", 1)[1])
        assert inside["callsign"] == "INSIDE"
        assert inside["aircraftId"] == 1
        assert fresh._clients[subscription_id].queue.empty()

        await positions.update_viewport(
            ViewportUpdate(
                subscription_id=uuid.UUID(subscription_id),
                min_latitude=51.0,
                max_latitude=52.0,
                min_longitude=-1.0,
                max_longitude=1.0,
            ),
            current_user=None,  # type: ignore[arg-type]
        )
        await aircraft_state_subscriber.send_aircraft_state(
            AircraftState(
                aircraft_id=2,
                latitude=51.5,
                longitude=-0.1,
                callsign="OUTSIDE",
            )
        )
        moved = json.loads((await events.__anext__()).split("data: ", 1)[1])
        assert moved["callsign"] == "OUTSIDE"
    finally:
        await events.aclose()

    assert not fresh.set_viewport(
        subscription_id,
        Viewport(
            min_latitude=0,
            max_latitude=1,
            min_longitude=0,
            max_longitude=1,
        ),
    )


@pytest.mark.asyncio
async def test_unknown_subscription_is_not_found():
    with pytest.raises(NotFoundError):
        await positions.update_viewport(
            ViewportUpdate(
                subscription_id=uuid.uuid4(),
                min_latitude=0,
                max_latitude=1,
                min_longitude=0,
                max_longitude=1,
            ),
            current_user=None,  # type: ignore[arg-type]
        )
