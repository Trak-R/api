"""Kafka topic names the persistence worker publishes to and subscribes from."""

from enum import StrEnum


class Topic(StrEnum):
    ADSB_BASESTATION = "adsb.basestation"
    AIRCRAFT_POSITIONS_LIVE = "aircraft.positions.live"
