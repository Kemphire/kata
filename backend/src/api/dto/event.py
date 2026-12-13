from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, PlainSerializer, field_validator

from api.db.models import EventCategory

IsoDatetime = Annotated[datetime, PlainSerializer(datetime.isoformat)]


class EventCreate(BaseModel):
    event_code: int
    name: str = Field(min_length=1, max_length=255)
    category: EventCategory
    ticket_price: float = Field(gt=0)
    venue: str = Field(min_length=1, max_length=255)
    starts_at: datetime
    capacity: int = Field(gt=0)

    @field_validator("starts_at", mode="after")
    @classmethod
    def _require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("starts_at must include a timezone")
        return value


class EventUpdate(BaseModel):
    event_code: int | None = None
    name: str | None = Field(default=None, min_length=1, max_length=255)
    category: EventCategory | None = None
    ticket_price: float | None = Field(default=None, gt=0)
    venue: str | None = Field(default=None, min_length=1, max_length=255)
    starts_at: datetime | None = None
    capacity: int | None = Field(default=None, gt=0)

    @field_validator("starts_at", mode="after")
    @classmethod
    def _require_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("starts_at must include a timezone")
        return value


class AddSeatsRequest(BaseModel):
    seats: int = Field(ge=1)


class EventFilters(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    venue: str | None = Field(default=None, min_length=1, max_length=255)
    category: EventCategory | None = None
    min_price: float | None = Field(default=None, ge=0)
    max_price: float | None = Field(default=None, gt=0)
    starts_after: datetime | None = None
    starts_before: datetime | None = None

    @field_validator("starts_after", "starts_before", mode="after")
    @classmethod
    def _require_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("must include a timezone")
        return value


class EventResponse(EventCreate):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    starts_at: IsoDatetime
    seats_remaining: int | None = None
