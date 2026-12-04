from datetime import UTC, date, datetime, timedelta

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    select,
)
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.pool import StaticPool


def utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    persona: Mapped[str] = mapped_column(String(32), default="coach")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    role: Mapped[str] = mapped_column(String(16))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class UsageDaily(Base):
    __tablename__ = "usage_daily"
    __table_args__ = (UniqueConstraint("user_id", "day", name="uq_usage_user_day"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    day: Mapped[str] = mapped_column(String(10))
    count: Mapped[int] = mapped_column(Integer, default=0)


class Purchase(Base):
    __tablename__ = "purchases"

    id: Mapped[int] = mapped_column(primary_key=True)
    charge_id: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    stars: Mapped[int] = mapped_column(Integer)
    days: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


def make_engine(url: str):
    kwargs = {}
    if ":memory:" in url:
        kwargs["poolclass"] = StaticPool
    return create_async_engine(url, **kwargs)


def make_session_factory(engine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)


async def init_db(engine) -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_or_create_user(session: AsyncSession, telegram_id: int) -> User:
    user = await session.scalar(select(User).where(User.telegram_id == telegram_id))
    if user is not None:
        return user
    user = User(telegram_id=telegram_id)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def add_message(session: AsyncSession, user_id: int, role: str, content: str) -> None:
    session.add(Message(user_id=user_id, role=role, content=content))
    await session.commit()


async def recent_messages(session: AsyncSession, user_id: int, limit: int = 10) -> list[Message]:
    rows = (
        await session.scalars(
            select(Message)
            .where(Message.user_id == user_id)
            .order_by(Message.id.desc())
            .limit(limit)
        )
    ).all()
    return list(reversed(rows))


async def free_used_today(session: AsyncSession, user_id: int) -> int:
    day = date.today().isoformat()
    row = await session.scalar(
        select(UsageDaily).where(UsageDaily.user_id == user_id, UsageDaily.day == day)
    )
    return int(row.count) if row is not None else 0


async def consume_free_message(session: AsyncSession, user_id: int, limit: int) -> bool:
    """Consume one free message. Returns False when the daily limit is reached."""
    day = date.today().isoformat()
    row = await session.scalar(
        select(UsageDaily).where(UsageDaily.user_id == user_id, UsageDaily.day == day)
    )
    if row is None:
        session.add(UsageDaily(user_id=user_id, day=day, count=1))
        await session.commit()
        return True
    if row.count >= limit:
        return False
    row.count += 1
    await session.commit()
    return True


async def active_until(session: AsyncSession, user_id: int) -> datetime | None:
    """Latest paid access expiry, or None if the user has no active pass."""
    purchases = (
        await session.scalars(select(Purchase).where(Purchase.user_id == user_id))
    ).all()
    now = utcnow()
    expiry = None
    for purchase in purchases:
        candidate = purchase.created_at + timedelta(days=purchase.days)
        if candidate > now and (expiry is None or candidate > expiry):
            expiry = candidate
    return expiry


async def grant_purchase(
    session: AsyncSession,
    user_id: int,
    charge_id: str,
    stars: int,
    days: int,
) -> bool:
    """Grant a pass idempotently. Returns False if this charge was already applied."""
    existing = await session.scalar(select(Purchase).where(Purchase.charge_id == charge_id))
    if existing is not None:
        return False
    session.add(Purchase(charge_id=charge_id, user_id=user_id, stars=stars, days=days))
    await session.commit()
    return True


async def count_purchases(session: AsyncSession) -> int:
    return int(await session.scalar(select(func.count()).select_from(Purchase)) or 0)
