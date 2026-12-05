"""FastStream application for the persistence worker."""

from faststream import FastStream

from streaming.configuration import broker
from trakr_persistence_worker import subscribers  # noqa: F401

app = FastStream(broker)
