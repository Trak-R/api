import asyncio
import json
from dataclasses import dataclass

from trakr_api.schemas.viewport import Viewport


def format_sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@dataclass(slots=True)
class _Client:
    queue: asyncio.Queue[str]
    viewport: Viewport | None = None


class EventBroadcaster:
    """Fan SSE messages out to connected clients.

    A client with a viewport receives an event only when ``position`` lies
    inside that box. A client without a viewport receives every event.
    """

    def __init__(self):
        self._clients: dict[str, _Client] = {}

    def subscribe(
        self,
        client_id: str,
        viewport: Viewport | None = None,
    ) -> asyncio.Queue[str]:
        queue: asyncio.Queue[str] = asyncio.Queue(maxsize=256)
        self._clients[client_id] = _Client(queue=queue, viewport=viewport)
        return queue

    def unsubscribe(self, client_id: str) -> None:
        self._clients.pop(client_id, None)

    def set_viewport(self, client_id: str, viewport: Viewport) -> bool:
        client = self._clients.get(client_id)
        if client is None:
            return False
        client.viewport = viewport
        return True

    async def broadcast(
        self,
        event: str,
        data: dict,
        *,
        position: tuple[float, float] | None = None,
    ) -> None:
        message = format_sse(event, data)
        for client in tuple(self._clients.values()):
            if client.viewport is not None and (
                position is None or not client.viewport.contains(*position)
            ):
                continue
            self._enqueue(client, message)

    def _enqueue(self, client: _Client, message: str) -> None:
        if client.queue.full():
            try:
                client.queue.get_nowait()
            except asyncio.QueueEmpty:
                pass
        client.queue.put_nowait(message)


broadcaster = EventBroadcaster()
