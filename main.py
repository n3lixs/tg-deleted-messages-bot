from __future__ import annotations

import asyncio
import logging
import os

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand, BotCommandScopeDefault

from app.business_handlers import router as business_router
from app.config import settings
from app.db import Database
from app.handlers import router as main_router


async def _health_server() -> web.AppRunner | None:
    port = os.getenv("PORT")
    if not port:
        return None

    async def handle(_request: web.Request) -> web.Response:
        return web.Response(text="ok")

    app = web.Application()
    app.router.add_get("/", handle)
    app.router.add_get("/health", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", int(port))
    await site.start()
    logging.info("Health server started on port %s", port)
    return runner


async def setup_commands(bot: Bot) -> None:
    commands = [
        BotCommand(command="start", description="Запуск / меню"),
        BotCommand(command="menu", description="Главное меню"),
        BotCommand(command="help", description="Помощь"),
        BotCommand(command="id", description="Показать ID"),
        BotCommand(command="connect", description="Подключить чат"),
        BotCommand(command="disconnect", description="Отключить чат"),
        BotCommand(command="chats", description="Список подключённых чатов"),
        BotCommand(command="status", description="Статус"),
        BotCommand(command="language", description="Сменить язык"),
        BotCommand(command="cancel", description="Отмена"),
    ]
    try:
        await bot.set_my_commands(commands, scope=BotCommandScopeDefault())
    except Exception:
        logging.exception("Failed to set bot commands (non-fatal)")


async def main() -> None:
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    db = Database(settings.db_path)
    await db.connect()

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())
    dp["db"] = db

    dp.include_router(main_router)
    dp.include_router(business_router)

    runner = await _health_server()
    await setup_commands(bot)

    logging.info("Bot started")
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        if runner:
            await runner.cleanup()
        await bot.session.close()
        await db.close()


if __name__ == "__main__":
    asyncio.run(main())
