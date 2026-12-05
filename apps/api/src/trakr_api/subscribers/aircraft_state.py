"""Fan live aircraft positions out to connected SSE clients.

A client that registered a viewport receives a position only when it falls
inside that box. A client with no viewport receives every position.
"""

import uuid

from aircraft.models import AircraftState
from streaming.configuration import Topic, broker
from trakr_api.realtime.broadcaster import broadcaster
from trakr_api.schemas import AircraftEvent

# Each API process needs every message so its own SSE clients stay current.
CONSUMER_GROUP_ID = f"trakr-api-{uuid.uuid4()}"


def _position(aircraft_state: AircraftState) -> tuple[float, float] | None:
    if aircraft_state.latitude is None or aircraft_state.longitude is None:
        return None
    return (aircraft_state.latitude, aircraft_state.longitude)


@broker.subscriber(Topic.AIRCRAFT_STATE_SNAPSHOT, group_id=CONSUMER_GROUP_ID)
async def send_aircraft_state(aircraft_state: AircraftState) -> None:
    await broadcaster.broadcast(
        AircraftEvent.AIRCRAFT_STATE_UPDATE,
        aircraft_state.model_dump(mode="json", by_alias=True),
        position=_position(aircraft_state),
    )
