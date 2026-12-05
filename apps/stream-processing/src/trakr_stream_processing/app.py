"""FastStream application for stream processing."""

from faststream import FastStream

from streaming.configuration import broker
from trakr_stream_processing import subscribers  # noqa: F401

app = FastStream(broker)
