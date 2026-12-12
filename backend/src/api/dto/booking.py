from typing import Literal
from uuid import UUID

from pydantic import AliasChoices, BaseModel, ConfigDict, Field

from api.dto.event import EventResponse, IsoDatetime


class BookingRequest(BaseModel):
    tickets: int = Field(ge=1)


class BookingUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tickets: int = Field(ge=1, validation_alias=AliasChoices("tickets", "ticket_count"))
    total_price: float
    status: Literal["cancelled", "confirmed"]

    created_at: IsoDatetime
    updated_at: IsoDatetime
    deleted_at: IsoDatetime | None

    event: EventResponse
    booked_by: BookingUserResponse
