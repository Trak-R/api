"""Kafka subscribers for the API.

Import handler modules so their `@broker.subscriber` decorators register
when the application starts.
"""

from trakr_api.subscribers import positions

__all__ = ["positions"]
