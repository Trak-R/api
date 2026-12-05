import asyncio
import json


class EventBroadcaster:
    def __init__(self):
        self.clients: set[asyncio.Queue[str]] = set()

    def subscribe(self) -> asyncio.Queue[str]:
        queue = asyncio.Queue(maxsize=256)
        self.clients.add(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue[str]):
        self.clients.discard(queue)

    async def broadcast(self, event: str, data: dict):
        message = f"event: {event}\ndata: {json.dumps(data)}\n\n"

        for queue in tuple(self.clients):
            if queue.full():
                try:
                    queue.get_nowait()
                except asyncio.QueueEmpty:
                    pass

            queue.put_nowait(message)


broadcaster = EventBroadcaster()
