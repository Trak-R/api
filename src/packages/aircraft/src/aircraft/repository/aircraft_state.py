"""Aircraft state repository."""

from aircraft.models.aircraft_state import AircraftState
from trakr_core.repository.base import BaseRepository


class AircraftStateRepository(BaseRepository[AircraftState]):
    def __init__(self):
        super().__init__(AircraftState)
