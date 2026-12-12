from datetime import UTC, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from api.db.models import EventCategory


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
    def _default_naive_to_utc(cls, value: datetime) -> datetime:
        return value.replace(tzinfo=UTC) if value.tzinfo is None else value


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
    def _default_naive_to_utc(cls, value: datetime | None) -> datetime | None:
        return (
            value.replace(tzinfo=UTC)
            if value is not None and value.tzinfo is None
            else value
        )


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
    def _default_naive_to_utc(cls, value: datetime | None) -> datetime | None:
        return (
            value.replace(tzinfo=UTC)
            if value is not None and value.tzinfo is None
            else value
        )


class EventResponse(EventCreate):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
