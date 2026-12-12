from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from api.db.models import EventCategory


class EventCreate(BaseModel):
    event_code: int
    name: str = Field(min_length=1, max_length=255)
    category: EventCategory
    ticket_price: float = Field(gt=0)
    venue: str = Field(min_length=1, max_length=255)
    starts_at: datetime
    capacity: int = Field(gt=0)


class EventUpdate(BaseModel):
    event_code: int | None = None
    name: str | None = Field(default=None, min_length=1, max_length=255)
    category: EventCategory | None = None
    ticket_price: float | None = Field(default=None, gt=0)
    venue: str | None = Field(default=None, min_length=1, max_length=255)
    starts_at: datetime | None = None
    capacity: int | None = Field(default=None, gt=0)


class EventResponse(EventCreate):
    id: UUID
