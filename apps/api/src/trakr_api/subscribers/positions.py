"""Fan live aircraft positions out to connected SSE clients."""

import uuid

from aircraft_telemetry.schemas import AircraftPosition
from streaming.configuration import Topic, broker
from trakr_api.realtime.broadcaster import broadcaster

# Each API process needs every message so its own SSE clients stay current.
CONSUMER_GROUP_ID = f"trakr-api-{uuid.uuid4()}"


@broker.subscriber(Topic.AIRCRAFT_POSITIONS_LIVE, group_id=CONSUMER_GROUP_ID)
async def on_aircraft_position(position: AircraftPosition) -> None:
    await broadcaster.broadcast("aircraft.position", position.model_dump())
