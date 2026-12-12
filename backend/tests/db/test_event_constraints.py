from datetime import datetime
from uuid import UUID, uuid4

import pytest
from fastapi import FastAPI
from sqlalchemy.exc import IntegrityError

from api.db.models import EventCategory, Events, Users

EVENT_CODE = 776


def _make_event(user_id: UUID, event_code: int) -> Events:
    return Events(
        event_code=event_code,
        name="Event 1",
        category=EventCategory.CONCERT,
        ticket_price=45.0,
        venue="New Delhi",
        starts_at=datetime.now(),
        capacity=100,
        user_id=user_id,
    )


async def _seed_user(session) -> Users:
    user = Users(
        name="Event Owner", email=f"{uuid4()}@example.com", password_hash="hashed"
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def test_duplicate_event_code_raises_integrity_error(app: FastAPI) -> None:
    session_factory = app.state.session_factory

    async with session_factory() as session:
        user = await _seed_user(session)
        session.add(_make_event(user.id, event_code=EVENT_CODE))
        await session.commit()

    async with session_factory() as session:
        other_user = await _seed_user(session)
        session.add(_make_event(other_user.id, event_code=EVENT_CODE))
        with pytest.raises(IntegrityError):
            await session.commit()


async def test_distinct_event_codes_can_be_created(app: FastAPI) -> None:
    session_factory = app.state.session_factory

    async with session_factory() as session:
        user = await _seed_user(session)
        session.add(_make_event(user.id, event_code=777))
        session.add(_make_event(user.id, event_code=778))
        await session.commit()


async def test_deleted_event_code_can_be_reused(app: FastAPI) -> None:
    session_factory = app.state.session_factory

    async with session_factory() as session:
        user = await _seed_user(session)
        event = _make_event(user.id, event_code=EVENT_CODE)
        session.add(event)
        await session.commit()
        event.deleted_at = datetime.now()
        await session.commit()

    async with session_factory() as session:
        other_user = await _seed_user(session)
        session.add(_make_event(other_user.id, event_code=EVENT_CODE))
        await session.commit()
