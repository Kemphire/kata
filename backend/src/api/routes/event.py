from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from api.core.deps import (
    get_event_service,
    require_permission,
)
from api.db.models import Event, User
from api.dto.event import (
    AddSeatsRequest,
    EventCreate,
    EventFilters,
    EventResponse,
    EventUpdate,
)
from api.exceptions.event import (
    DuplicateEventCode,
    EventAlreadyStarted,
    EventConstraintViolation,
    EventDoesNotExist,
    EventNotOwned,
)
from api.services.event import EventService

router = APIRouter()

EventServiceDep = Annotated[EventService, Depends(get_event_service)]


async def fill_remaining_seats(
    event_service: EventService, event: Event
) -> EventResponse:
    """EventResponse with remaining seats = capacity − confirmed tickets."""
    return EventResponse.model_validate(event).model_copy(
        update={"seats_remaining": await event_service.seats_remaining(event)}
    )


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
)
async def create_event(
    request: EventCreate,
    user: Annotated[User, Depends(require_permission("event", "create"))],
    event_service: EventServiceDep,
) -> EventResponse:
    try:
        event = await event_service.create_event(owner_id=user.id, data=request)
    except DuplicateEventCode as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event code already exists",
        ) from exc
    except EventConstraintViolation as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event violates a data constraint",
        ) from exc
    return await fill_remaining_seats(event_service, event)


@router.get("")
async def list_events(event_service: EventServiceDep) -> list[EventResponse]:
    events = await event_service.list_events()
    return [
        EventResponse.model_validate(event).model_copy(
            update={"seats_remaining": max(event.capacity - booked, 0)}
        )
        for event, booked in events
    ]


@router.get("/search")
async def search_events(
    event_service: EventServiceDep,
    filters: Annotated[EventFilters, Query()]
) -> list[EventResponse]:
    events = await event_service.search_events(filters)
    return [
        EventResponse.model_validate(event).model_copy(
            update={"seats_remaining": max(event.capacity - booked, 0)}
        )
        for event, booked in events
    ]


@router.put("/{id}")
async def update_event(
    id: UUID,
    request: EventUpdate,
    user: Annotated[User, Depends(require_permission("event", "update"))],
    event_service: EventServiceDep,
) -> EventResponse:
    try:
        event = await event_service.update_event(
            event_id=id, owner_id=user.id, data=request
        )
    except EventDoesNotExist as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        ) from exc
    except EventNotOwned as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not the event owner",
        ) from exc
    except DuplicateEventCode as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event code already exists",
        ) from exc
    except EventConstraintViolation as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event violates a data constraint",
        ) from exc
    return await fill_remaining_seats(event_service, event)


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_event(
    id: UUID,
    user: Annotated[User, Depends(require_permission("event", "delete"))],
    event_service: EventServiceDep,
) -> None:
    try:
        await event_service.delete_event(event_id=id, owner_id=user.id)
    except EventDoesNotExist as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        ) from exc
    except EventNotOwned as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not the event owner",
        ) from exc


@router.post("/{id}/add-seats")
async def add_seats_to_event(
    id: UUID,
    request: AddSeatsRequest,
    user: Annotated[User, Depends(require_permission("event", "update"))],
    event_service: EventServiceDep,
) -> EventResponse:
    try:
        event = await event_service.add_seats(
            event_id=id, owner_id=user.id, seats=request.seats
        )
    except EventDoesNotExist as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        ) from exc
    except EventNotOwned as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not the event owner",
        ) from exc
    except EventAlreadyStarted as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event has already started",
        ) from exc
    return await fill_remaining_seats(event_service, event)
