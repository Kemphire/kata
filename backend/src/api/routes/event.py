from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, status

from api.core.deps import require_auth
from api.db.models import EventCategory
from api.dto.auth import TokenPayload
from api.dto.event import EventCreate, EventResponse, EventUpdate

router = APIRouter()

SKELETON_EVENT = {
    "event_code": 1,
    "name": "Skeleton Event",
    "category": EventCategory.CONFERENCE,
    "ticket_price": 10.0,
    "venue": "TBD",
    "starts_at": datetime.now(UTC),
    "capacity": 1,
}


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
)
async def create_event(
    request: EventCreate, user: Annotated[TokenPayload, require_auth]
) -> EventResponse:
    # TODO: persist event owned by user.sub
    return EventResponse(id=uuid4(), **request.model_dump())


@router.get("")
async def list_events() -> list[EventResponse]:
    # TODO: query upcoming events
    return []


@router.get("/search")
async def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: EventCategory | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    starts_after: datetime | None = None,
    starts_before: datetime | None = None,
) -> list[EventResponse]:
    # TODO: filter events by the given params
    return []


@router.put("/{event_id}")
async def update_event(
    event_id: UUID, request: EventUpdate, user: Annotated[TokenPayload, require_auth]
) -> EventResponse:
    # TODO: persist updates; skeleton merges changes onto a canned event
    changes = request.model_dump(exclude_none=True)
    return EventResponse(id=event_id, **{**SKELETON_EVENT, **changes})


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_event(
    event_id: UUID, user: Annotated[TokenPayload, require_auth]
) -> None:
    # TODO: delete event
    return None
