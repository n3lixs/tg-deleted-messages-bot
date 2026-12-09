from __future__ import annotations

import logging
from typing import Any

from aiogram import Bot, Router

from .db import Database
from .utils import format_deleted_message

router = Router()


async def _send_deleted_payload(bot: Bot, owner_id: int, row: dict[str, Any], lang: str) -> None:
    text = format_deleted_message(row, lang=lang)
    content_type = row.get("content_type")
    file_id = row.get("file_id")
    caption = row.get("caption")

    if content_type in {"photo", "video", "animation", "document", "voice", "audio", "video_note", "sticker"} and file_id:
        await bot.send_message(owner_id, text)
        try:
            if content_type == "photo":
                await bot.send_photo(owner_id, photo=file_id, caption=caption or None)
            elif content_type == "video":
                await bot.send_video(owner_id, video=file_id, caption=caption or None)
            elif content_type == "animation":
                await bot.send_animation(owner_id, animation=file_id, caption=caption or None)
            elif content_type == "document":
                await bot.send_document(owner_id, document=file_id, caption=caption or None)
            elif content_type == "voice":
                await bot.send_voice(owner_id, voice=file_id, caption=caption or None)
            elif content_type == "audio":
                await bot.send_audio(owner_id, audio=file_id, caption=caption or None)
            elif content_type == "video_note":
                await bot.send_video_note(owner_id, video_note=file_id)
            elif content_type == "sticker":
                await bot.send_sticker(owner_id, sticker=file_id)
        except Exception:
            logging.exception("Failed to send deleted media payload to owner %s", owner_id)
        return

    await bot.send_message(owner_id, text)

# NOTE:
# Telegram Bot API does not provide a general "deleted_messages" update for ordinary private chats.
# Deleted-message updates are available for Telegram Business via `deleted_business_messages`.
# This router is kept as a safe placeholder for future/non-business deletion handling.
