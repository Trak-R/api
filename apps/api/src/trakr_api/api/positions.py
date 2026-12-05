"""Server-sent stream of live aircraft positions."""

import asyncio
import uuid
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import StreamingResponse

from identity.dependencies import authorization
from identity.models.user import User
from trakr_api.realtime.broadcaster import broadcaster, format_sse
from trakr_api.schemas.viewport import ViewportQuery, ViewportUpdate
from trakr_core.exceptions import ERROR_RESPONSES, NotFoundError

router = APIRouter(prefix="/aircraft-positions", tags=["Aircraft positions"])

_KEEPALIVE_SECONDS = 15


@router.get(
    "/stream",
    responses=ERROR_RESPONSES,
    summary="Stream live aircraft positions",
)
async def stream_positions(
    bounds: Annotated[ViewportQuery, Query()],
    current_user: User = Depends(authorization()),
) -> StreamingResponse:
    """Stream aircraft.state events for the caller's viewport.

    The first event is ``aircraft.subscription``. Pass its subscriptionId
    to ``PUT /aircraft-positions/viewport`` when the map moves. With no
    bounding box, every aircraft position is sent.
    """

    async def events() -> AsyncIterator[str]:
        subscription_id = str(uuid.uuid4())
        queue = broadcaster.subscribe(subscription_id, bounds.to_viewport())
        try:
            yield format_sse(
                "aircraft.subscription",
                {"subscriptionId": subscription_id},
            )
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
            broadcaster.unsubscribe(subscription_id)

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.put(
    "/viewport",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
    responses=ERROR_RESPONSES,
    summary="Update the bounding box for a position stream",
)
async def update_viewport(
    body: ViewportUpdate,
    current_user: User = Depends(authorization()),
) -> None:
    """Limit an open stream to aircraft inside this viewport."""
    if not broadcaster.set_viewport(str(body.subscription_id), body.to_viewport()):
        raise NotFoundError("Aircraft position stream", str(body.subscription_id))
