from faststream import Depends

from aircraft_telemetry.models import AircraftTelemetry
from aircraft_telemetry.schemas import AircraftPosition
from aircraft_telemetry.services import AircraftTelemetryService
from streaming.configuration import Topic, broker
from trakr_persistence_worker.consumer import CONSUMER_GROUP_ID


def get_telemetry_service() -> AircraftTelemetryService:
    return AircraftTelemetryService()


@broker.subscriber(Topic.ADSB_BASESTATION, group_id=CONSUMER_GROUP_ID)
async def ingest_telemetry(
    message: AircraftTelemetry,
    service: AircraftTelemetryService = Depends(get_telemetry_service),
) -> None:
    new_model = await service.create(message)
    pos = AircraftPosition(
        callsign=str(new_model.address),
        lat=124.4,
        lon=120.2,
    )
    await broker.publish(pos, Topic.AIRCRAFT_POSITIONS_LIVE)
