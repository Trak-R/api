"""Kafka topic names shared by Trakr services."""

from enum import StrEnum


class Topic(StrEnum):
    ADSB_BASESTATION = "adsb.basestation"
    AIRCRAFT_POSITIONS_LIVE = "aircraft.positions.live"
