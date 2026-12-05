from faststream import Depends

from aircraft.services.aircraft import AircraftService
from aircraft.services.aircraft_state import AircraftStateService
from aircraft_telemetry.models import AircraftTelemetry
from aircraft_telemetry.services import AircraftTelemetryService
from streaming.configuration import Topic, broker
from trakr_stream_processing.consumer import CONSUMER_GROUP_ID


def get_telemetry_service() -> AircraftTelemetryService:
    return AircraftTelemetryService()

def get_aircraft_service() -> AircraftService:
    return AircraftService()


@broker.subscriber(Topic.ADSB_BASESTATION, group_id=CONSUMER_GROUP_ID)
async def ingest_telemetry(
    message: AircraftTelemetry,
    service: AircraftTelemetryService = Depends(get_telemetry_service),
) -> None:
    new_model = await service.create(message)
    await broker.publish(new_model.model_dump(mode="json"), Topic.AIRCRAFT_TELEMETRY_PERSISTED)

@broker.subscriber(Topic.AIRCRAFT_TELEMETRY_PERSISTED, group_id=CONSUMER_GROUP_ID)
async def push_aircraft_state_snapshot(
    message: AircraftTelemetry,
    aircraft_service: AircraftService = Depends(get_aircraft_service),
) -> None:
    snapshot = await aircraft_service.push_state_snapshot(message)
    await broker.publish(snapshot.model_dump(mode="json"), Topic.AIRCRAFT_STATE_SNAPSHOT)
