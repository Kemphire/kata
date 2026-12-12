from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class BookingRequest(BaseModel):
    tickets: int = Field(ge=1)

class BookingResponse(BaseModel):
    id: UUID
    tickets: int = Field(ge=1)
    total_price: float
    status: Literal["cancelled","confirmed"]

    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None
