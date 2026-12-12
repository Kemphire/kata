from uuid import UUID

from fastapi import APIRouter

from api.core.deps import CurrentUser
from api.dto.booking import BookingRequest, BookingResponse
from api.routes.event import router as event_router

router = APIRouter()

@event_router.post("/{id}/book", response_model=BookingResponse)
async def book_event(id: UUID, user: CurrentUser):
    ...

@router.get("/me", response_model=list[BookingResponse])
async def list_bookings(request: BookingRequest,user: CurrentUser):
    ...

@router.post("/{id}/cancel", response_model=BookingResponse)
async def cancel_booking(id: UUID, user: CurrentUser):
    ...
