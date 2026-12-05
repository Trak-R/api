"""Kafka topic names shared by Trakr services."""

from enum import StrEnum


class Topic(StrEnum):
    ADSB_BASESTATION = "adsb.basestation"
    AIRCRAFT_TELEMETRY_PERSISTED = "aircraft.telemetry.persisted"
    AIRCRAFT_STATE_SNAPSHOT = "aircraft.snapshot.live"
