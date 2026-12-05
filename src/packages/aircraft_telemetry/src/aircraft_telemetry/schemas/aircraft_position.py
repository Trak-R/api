from pydantic import BaseModel


class AircraftPosition(BaseModel):
    callsign: str
    lat: float
    lon: float
