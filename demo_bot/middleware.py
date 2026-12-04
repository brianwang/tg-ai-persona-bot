import time
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject


class DbSessionMiddleware(BaseMiddleware):
    """Open one async DB session per update and inject it as ``session``."""

    def __init__(self, session_factory) -> None:
        self.session_factory = session_factory

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        async with self.session_factory() as session:
            data["session"] = session
            return await handler(event, data)


class DepsMiddleware(BaseMiddleware):
    """Inject settings and the LLM client into handlers."""

    def __init__(self, settings, llm) -> None:
        self.settings = settings
        self.llm = llm

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        data["settings"] = self.settings
        data["llm"] = self.llm
        return await handler(event, data)


class ThrottleMiddleware(BaseMiddleware):
    """Drop rapid-fire chat messages; commands are always allowed."""

    def __init__(self, min_interval: float = 1.0) -> None:
        self.min_interval = min_interval
        self.last: dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user = getattr(event, "from_user", None)
        text = getattr(event, "text", None)
        if user is not None and isinstance(text, str) and not text.startswith("/"):
            now = time.monotonic()
            previous = self.last.get(user.id)
            self.last[user.id] = now
            if previous is not None and now - previous < self.min_interval:
                return None
        return await handler(event, data)
