from __future__ import annotations

import logging
from typing import Any

from aiogram import Bot, Router
from aiogram.types import BusinessConnection, BusinessMessagesDeleted, Message

from .db import Database
from .texts import LANG_RU, t
from .utils import build_stored_message, format_deleted_message

router = Router()


@router.business_connection()
async def on_business_connection(connection: BusinessConnection, db: Database) -> None:
    # Save owner mapping so we know where to forward deleted messages.
    await db.upsert_business_connection(connection.id, connection.user.id)
    await db.ensure_user(connection.user.id, LANG_RU)
    logging.info("Business connection registered: %s -> user %s", connection.id, connection.user.id)

    # Notify user in PM (works only if user already started the bot)
    try:
        lang = await db.get_language(connection.user.id)
        status = "подключено" if connection.is_enabled else "отключено"
        status_en = "connected" if connection.is_enabled else "disconnected"
        if lang == "en":
            msg = (
                f"✅ Business connection {status_en}.\n"
                f"connection_id: <code>{connection.id}</code>\n\n"
                "I will now cache business messages and send you deleted ones."
            )
        else:
            msg = (
                f"✅ Business-подключение {status}.\n"
                f"connection_id: <code>{connection.id}</code>\n\n"
                "Теперь я буду сохранять business-сообщения и присылать тебе удалённые."
            )
        await connection.bot.send_message(connection.user.id, msg)
    except Exception:
        logging.info("Could not notify user %s about business connection", connection.user.id)


@router.business_message()
async def on_business_message(message: Message, db: Database) -> None:
    # Cache business messages (incoming/outgoing in private chats connected via Business mode)
    try:
        stored = build_stored_message(message)
        await db.save_message(stored)
    except Exception:
        logging.exception("Failed to cache business message")


@router.edited_business_message()
async def on_edited_business_message(message: Message, db: Database) -> None:
    try:
        stored = build_stored_message(message)
        await db.save_message(stored)
    except Exception:
        logging.exception("Failed to cache edited business message")


async def _send_deleted_payload(bot: Bot, owner_id: int, row: dict[str, Any], lang: str) -> None:
    text = format_deleted_message(row, lang=lang)
    content_type = row.get("content_type")
    file_id = row.get("file_id")
    caption = row.get("caption")

    # Send text first, then media (if any)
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


@router.deleted_business_messages()
async def on_deleted_business_messages(event: BusinessMessagesDeleted, bot: Bot, db: Database) -> None:
    owner_id = await db.get_business_owner(event.business_connection_id)
    if not owner_id:
        logging.warning(
            "No owner mapping for business_connection_id=%s; cannot deliver deleted messages",
            event.business_connection_id,
        )
        return

    lang = await db.get_language(owner_id)
    chat_title = event.chat.title or event.chat.full_name or event.chat.username or str(event.chat.id)

    for message_id in event.message_ids:
        row = await db.get_message(event.chat.id, message_id)
        if not row:
            try:
                if lang == "en":
                    msg = (
                        f"🗑 Deleted message in chat {chat_title} (message_id={message_id}), "
                        "but the original was not saved (bot didn't see it before, or DB was cleared)."
                    )
                else:
                    msg = (
                        f"🗑 Удалённое сообщение в чате {chat_title} (message_id={message_id}), "
                        "но оригинал не был сохранён (бот не видел это сообщение раньше или база была очищена)."
                    )
                await bot.send_message(owner_id, msg)
            except Exception:
                logging.exception("Failed to send missing-cache notice to %s", owner_id)
            continue

        data = dict(row)
        try:
            await _send_deleted_payload(bot, owner_id, data, lang)
        except Exception:
            logging.exception("Failed to deliver deleted business message to owner %s", owner_id)
        finally:
            await db.delete_message_record(event.chat.id, message_id)
