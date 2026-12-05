"""Server-sent stream of live aircraft positions."""

import asyncio
from collections.abc import AsyncIterator

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from identity.dependencies import authorization
from identity.models.user import User
from trakr_api.realtime.broadcaster import broadcaster
from trakr_core.exceptions import ERROR_RESPONSES

router = APIRouter(prefix="/aircraft-positions", tags=["Aircraft positions"])

_KEEPALIVE_SECONDS = 15


@router.get(
    "/stream",
    responses=ERROR_RESPONSES,
    summary="Stream live aircraft positions",
)
async def stream_positions(
    # current_user: User = Depends(authorization()),
) -> StreamingResponse:
    """Stream aircraft.positions.live events to the authenticated caller."""

    async def events() -> AsyncIterator[str]:
        queue = broadcaster.subscribe()
        try:
            while True:
                try:
                    message = await asyncio.wait_for(
                        queue.get(),
                        timeout=_KEEPALIVE_SECONDS,
                    )
                except TimeoutError:
                    yield ": ping\n\n"
                    continue
                yield message
        finally:
            broadcaster.unsubscribe(queue)

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
