from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from aegis.db import Position


def list_positions(session: Session) -> list[Position]:
    return list(session.scalars(select(Position)))


def session_positions(factory: sessionmaker[Session]) -> list[Position]:
    with factory() as session:
        return list_positions(session)
