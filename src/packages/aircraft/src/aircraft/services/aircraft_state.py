"""Aircraft state service."""

from aircraft.models.aircraft_state import AircraftState
from aircraft.repository.aircraft_state import AircraftStateRepository
from trakr_core.services.base import BaseService


class AircraftStateService(BaseService[AircraftState]):
    def __init__(self):
        super().__init__(AircraftState)
        self.repository = AircraftStateRepository()
