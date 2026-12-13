from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from api.core.deps import get_booking_service, get_event_service, require_permission
from api.db.models import Booking, User
from api.dto.booking import BookingRequest, BookingResponse
from api.exceptions.booking import (
    BookingDoesNotExist,
    BookingNotOwned,
    EventAlreadyStarted,
    InsufficientCapacity,
)
from api.exceptions.event import EventDoesNotExist
from api.routes.event import fill_remaining_seats
from api.routes.event import router as event_router
from api.services.booking import BookingService
from api.services.event import EventService

router = APIRouter()

BookingServiceDep = Annotated[BookingService, Depends(get_booking_service)]
EventServiceDep = Annotated[EventService, Depends(get_event_service)]


async def booking_response(
    booking: Booking, event_service: EventService
) -> BookingResponse:
    """BookingResponse whose nested event carries its remaining seats."""
    return BookingResponse.model_validate(booking).model_copy(
        update={"event": await fill_remaining_seats(event_service, booking.event)}
    )


@event_router.post(
    "/{id}/book",
    status_code=status.HTTP_201_CREATED,
    response_model=BookingResponse,
)
async def book_event(
    id: UUID,
    request: BookingRequest,
    user: Annotated[User, Depends(require_permission("bookings", "create"))],
    booking_service: BookingServiceDep,
    event_service: EventServiceDep,
) -> BookingResponse:
    try:
        booking = await booking_service.book_event(
            event_id=id, user_id=user.id, tickets=request.tickets
        )
    except EventDoesNotExist as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        ) from exc
    except InsufficientCapacity as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Not enough capacity",
        ) from exc
    except EventAlreadyStarted as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event has already started",
        ) from exc
    return await booking_response(booking, event_service)


@router.get("/me", response_model=list[BookingResponse])
async def list_bookings(
    user: Annotated[User, Depends(require_permission("bookings", "read"))],
    booking_service: BookingServiceDep,
    event_service: EventServiceDep,
) -> list[BookingResponse]:
    bookings = await booking_service.list_bookings(user_id=user.id)
    return [await booking_response(booking, event_service) for booking in bookings]


@router.post("/{id}/cancel", response_model=BookingResponse)
async def cancel_booking(
    id: UUID,
    user: Annotated[User, Depends(require_permission("bookings", "update"))],
    booking_service: BookingServiceDep,
    event_service: EventServiceDep,
) -> BookingResponse:
    try:
        booking = await booking_service.cancel_booking(booking_id=id, user_id=user.id)
    except BookingDoesNotExist as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found",
        ) from exc
    except BookingNotOwned as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not the booking owner",
        ) from exc
    except EventAlreadyStarted as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event has already started",
        ) from exc
    return await booking_response(booking, event_service)
