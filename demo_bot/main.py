import asyncio
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from loguru import logger

from demo_bot import db, handlers, payments
from demo_bot.config import Settings
from demo_bot.llm import LLMClient
from demo_bot.middleware import (
    DbSessionMiddleware,
    DepsMiddleware,
    ThrottleMiddleware,
)


def build_dispatcher(settings: Settings, session_factory, llm: LLMClient, bot: Bot) -> Dispatcher:
    dispatcher = Dispatcher()
    for observer in (dispatcher.message, dispatcher.callback_query):
        observer.middleware(DbSessionMiddleware(session_factory))
        observer.middleware(DepsMiddleware(settings, llm))
    dispatcher.message.middleware(ThrottleMiddleware())
    dispatcher.include_router(handlers.router)
    dispatcher.include_router(payments.router)
    return dispatcher


async def main() -> None:
    settings = Settings()
    Path(settings.db_path).parent.mkdir(parents=True, exist_ok=True)

    engine = db.make_engine(f"sqlite+aiosqlite:///{settings.db_path}")
    await db.init_db(engine)
    session_factory = db.make_session_factory(engine)

    llm = LLMClient(settings.llm_base_url, settings.llm_api_key, settings.llm_model)
    bot = Bot(
        settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dispatcher = build_dispatcher(settings, session_factory, llm, bot)

    logger.info("demo bot starting")
    try:
        await dispatcher.start_polling(bot)
    finally:
        await bot.session.close()
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
