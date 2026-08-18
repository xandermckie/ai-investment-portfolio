from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from aegis.config import Settings
from aegis.constants import KILL_SWITCH_KEY


class Base(DeclarativeBase):
    pass


class Trade(Base):
    __tablename__ = "trades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    symbol: Mapped[str] = mapped_column(String(16), nullable=False)
    side: Mapped[str] = mapped_column(String(8), nullable=False)
    qty: Mapped[float] = mapped_column(Float, nullable=False)
    notional: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    source: Mapped[str] = mapped_column(String(24), nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)


class Position(Base):
    __tablename__ = "positions"

    symbol: Mapped[str] = mapped_column(String(16), primary_key=True)
    qty: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    avg_price: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)


class AppSetting(Base):
    __tablename__ = "settings"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[str] = mapped_column(Text, nullable=False)


class CashBalance(Base):
    __tablename__ = "cash"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


def make_engine(settings: Settings):
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    url = f"sqlite:///{settings.sqlite_path.as_posix()}"
    engine = create_engine(url, future=True)
    Base.metadata.create_all(engine)
    return engine


def make_session_factory(settings: Settings) -> sessionmaker[Session]:
    engine = make_engine(settings)
    factory = sessionmaker(bind=engine, expire_on_commit=False, future=True)
    with factory() as session:
        _ensure_defaults(session, settings)
        session.commit()
    return factory


def _ensure_defaults(session: Session, settings: Settings) -> None:
    if session.get(AppSetting, KILL_SWITCH_KEY) is None:
        session.add(AppSetting(key=KILL_SWITCH_KEY, value="false"))
    cash = session.get(CashBalance, 1)
    if cash is None:
        session.add(
            CashBalance(
                id=1,
                amount=settings.paper_capital,
                updated_at=datetime.now(UTC),
            )
        )


@contextmanager
def session_scope(factory: sessionmaker[Session]) -> Iterator[Session]:
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def is_kill_switch_on(session: Session) -> bool:
    row = session.get(AppSetting, KILL_SWITCH_KEY)
    return bool(row and row.value.lower() == "true")


def set_kill_switch(session: Session, enabled: bool) -> None:
    row = session.get(AppSetting, KILL_SWITCH_KEY)
    if row is None:
        session.add(AppSetting(key=KILL_SWITCH_KEY, value="true" if enabled else "false"))
        return
    row.value = "true" if enabled else "false"


def list_trades(session: Session, limit: int = 100) -> list[Trade]:
    stmt = select(Trade).order_by(Trade.id.desc()).limit(limit)
    return list(session.scalars(stmt))
