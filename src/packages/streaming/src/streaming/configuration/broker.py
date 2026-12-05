"""Shared Kafka broker for Trakr services."""

from faststream.kafka import KafkaBroker

from trakr_core.config import get_settings

settings = get_settings()

broker = KafkaBroker(settings.KAFKA_BOOTSTRAP_SERVERS)
