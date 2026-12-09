from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from .db import Database
from .texts import (
    LANG_RU,
    back_to_instruction_kb,
    connect_kb,
    instruction_kb,
    language_kb,
    main_menu_kb,
    t,
)
from .utils import build_stored_message

router = Router()


class ConnectStates(StatesGroup):
    waiting_chat_id = State()


async def _get_lang(db: Database, user_id: int | None) -> str:
    if not user_id:
        return LANG_RU
    await db.ensure_user(user_id, LANG_RU)
    return await db.get_language(user_id)


async def _send_main_menu(message: Message, lang: str, text: str | None = None) -> None:
    await message.answer(text or t(lang, "welcome"), reply_markup=main_menu_kb(lang))


@router.message(CommandStart())
async def cmd_start(message: Message, db: Database, state: FSMContext) -> None:
    await state.clear()
    if not message.from_user:
        await message.answer(t(LANG_RU, "unknown_user"))
        return
    await db.ensure_user(message.from_user.id, LANG_RU)
    lang = await db.get_language(message.from_user.id)
    # Show language selector first for convenience, then menu
    await message.answer(t(lang, "choose_language"), reply_markup=language_kb())
    await message.answer(t(lang, "welcome"), reply_markup=main_menu_kb(lang))


@router.message(Command("menu"))
async def cmd_menu(message: Message, db: Database, state: FSMContext) -> None:
    await state.clear()
    lang = await _get_lang(db, message.from_user.id if message.from_user else None)
    await _send_main_menu(message, lang)


@router.message(Command("help"))
async def cmd_help(message: Message, db: Database, state: FSMContext) -> None:
    await state.clear()
    lang = await _get_lang(db, message.from_user.id if message.from_user else None)
    await message.answer(t(lang, "help"), reply_markup=main_menu_kb(lang))


@router.message(Command("language"))
async def cmd_language(message: Message, db: Database) -> None:
    lang = await _get_lang(db, message.from_user.id if message.from_user else None)
    await message.answer(t(lang, "choose_language"), reply_markup=language_kb())


@router.message(Command("id"))
async def cmd_id(message: Message, db: Database) -> None:
    lang = await _get_lang(db, message.from_user.id if message.from_user else None)
    await message.answer(
        t(
            lang,
            "id_info",
            user_id=message.from_user.id if message.from_user else "unknown",
            chat_id=message.chat.id,
        ),
        reply_markup=main_menu_kb(lang),
    )


@router.message(Command("status"))
async def cmd_status(message: Message, db: Database) -> None:
    lang = await _get_lang(db, message.from_user.id if message.from_user else None)
    user_id = message.from_user.id if message.from_user else 0
    subs = await db.list_subscriptions(user_id) if user_id else []
    business_count = await db.count_business_connections(user_id) if user_id else 0
    cached_count = await db.count_cached_messages()
    lang_label = "Русский" if lang == LANG_RU else "English"
    await message.answer(
        t(
            lang,
            "status",
            user_id=user_id or "unknown",
            language=lang_label,
            business_count=business_count,
            subs_count=len(subs),
            cached_count=cached_count,
        ),
        reply_markup=main_menu_kb(lang),
    )


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, db: Database, state: FSMContext) -> None:
    lang = await _get_lang(db, message.from_user.id if message.from_user else None)
    await state.clear()
    await message.answer(t(lang, "cancelled"), reply_markup=main_menu_kb(lang))


async def _connect_chat(message: Message, db: Database, owner_id: int, chat_id: int) -> None:
    lang = await _get_lang(db, owner_id)
    chat_title = str(chat_id)
    try:
        chat = await message.bot.get_chat(chat_id)  # type: ignore[union-attr]
        chat_title = chat.title or chat.full_name or chat.username or str(chat_id)
    except Exception:
        pass
    await db.add_subscription(owner_id, chat_id, chat_title)
    await message.answer(
        t(lang, "chat_connected", title=chat_title, chat_id=chat_id),
        reply_markup=main_menu_kb(lang),
    )


@router.message(Command("connect"))
async def cmd_connect(message: Message, command: CommandObject, db: Database, state: FSMContext) -> None:
    await state.clear()
    if not message.from_user:
        await message.answer(t(LANG_RU, "unknown_user"))
        return
    lang = await _get_lang(db, message.from_user.id)
    owner_id = message.from_user.id
    arg = (command.args or "").strip()

    if not arg:
        if message.chat.type in {ChatType.GROUP, ChatType.SUPERGROUP}:
            await _connect_chat(message, db, owner_id, message.chat.id)
            return
        await message.answer(t(lang, "connect_menu"), reply_markup=connect_kb(lang))
        return

    try:
        chat_id = int(arg)
    except ValueError:
        await message.answer(t(lang, "invalid_chat_id"), reply_markup=main_menu_kb(lang))
        return

    await _connect_chat(message, db, owner_id, chat_id)


@router.message(Command("disconnect"))
async def cmd_disconnect(message: Message, command: CommandObject, db: Database) -> None:
    if not message.from_user:
        await message.answer(t(LANG_RU, "unknown_user"))
        return
    lang = await _get_lang(db, message.from_user.id)
    arg = (command.args or "").strip()
    if not arg:
        await message.answer(t(lang, "disconnect_usage"), reply_markup=main_menu_kb(lang))
        return
    try:
        chat_id = int(arg)
    except ValueError:
        await message.answer(t(lang, "invalid_chat_id"), reply_markup=main_menu_kb(lang))
        return

    ok = await db.remove_subscription(message.from_user.id, chat_id)
    if ok:
        await message.answer(t(lang, "chat_disconnected", chat_id=chat_id), reply_markup=main_menu_kb(lang))
    else:
        await message.answer(t(lang, "chat_not_found"), reply_markup=main_menu_kb(lang))


def _chats_inline_kb(rows: list, lang: str) -> InlineKeyboardMarkup:
    buttons = []
    for row in rows[:20]:
        title = str(row["chat_title"])
        if len(title) > 28:
            title = title[:25] + "..."
        buttons.append([InlineKeyboardButton(text=f"❌ {title}", callback_data=f"unsub:{row['chat_id']}")])
    buttons.append([InlineKeyboardButton(text=t(lang, "menu_connect"), callback_data="menu:connect")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@router.message(Command("chats"))
async def cmd_chats(message: Message, db: Database) -> None:
    if not message.from_user:
        await message.answer(t(LANG_RU, "unknown_user"))
        return
    lang = await _get_lang(db, message.from_user.id)
    rows = await db.list_subscriptions(message.from_user.id)
    if not rows:
        await message.answer(t(lang, "no_chats"), reply_markup=main_menu_kb(lang))
        return

    lines = [t(lang, "chats_list_title"), ""]
    for row in rows:
        lines.append(f"• {row['chat_title']} (<code>{row['chat_id']}</code>)")
    lines.append("")
    lines.append("Нажми кнопку ниже, чтобы отключить чат." if lang == LANG_RU else "Press a button below to disconnect a chat.")
    await message.answer("\n".join(lines), reply_markup=_chats_inline_kb(rows, lang))


# ----- Text menu buttons -----

@router.message(F.text.in_({"📘 Инструкция", "📘 Setup guide"}))
async def menu_instruction(message: Message, db: Database, state: FSMContext) -> None:
    await state.clear()
    lang = await _get_lang(db, message.from_user.id if message.from_user else None)
    await message.answer(t(lang, "instruction_title"), reply_markup=instruction_kb(lang))


@router.message(F.text.in_({"🔌 Подключить чат", "🔌 Connect chat"}))
async def menu_connect(message: Message, db: Database, state: FSMContext) -> None:
    await state.clear()
    lang = await _get_lang(db, message.from_user.id if message.from_user else None)
    await message.answer(t(lang, "connect_menu"), reply_markup=connect_kb(lang))


@router.message(F.text.in_({"📋 Мои чаты", "📋 My chats"}))
async def menu_chats(message: Message, db: Database, state: FSMContext) -> None:
    await state.clear()
    await cmd_chats(message, db)


@router.message(F.text.in_({"⚙️ Статус", "⚙️ Status"}))
async def menu_status(message: Message, db: Database, state: FSMContext) -> None:
    await state.clear()
    await cmd_status(message, db)


@router.message(F.text.in_({"🌐 Язык", "🌐 Language"}))
async def menu_language(message: Message, db: Database, state: FSMContext) -> None:
    await state.clear()
    await cmd_language(message, db)


@router.message(F.text.in_({"ℹ️ Помощь", "ℹ️ Help"}))
async def menu_help(message: Message, db: Database, state: FSMContext) -> None:
    await state.clear()
    await cmd_help(message, db, state)


# ----- Callbacks -----

@router.callback_query(F.data.startswith("lang:"))
async def cb_set_language(callback: CallbackQuery, db: Database) -> None:
    if not callback.from_user:
        await callback.answer()
        return
    lang = callback.data.split(":", 1)[1]
    if lang not in {"ru", "en"}:
        lang = LANG_RU
    await db.set_language(callback.from_user.id, lang)
    await callback.message.answer(t(lang, "language_set"), reply_markup=main_menu_kb(lang))  # type: ignore[union-attr]
    await callback.answer()


@router.callback_query(F.data == "menu:instruction")
async def cb_menu_instruction(callback: CallbackQuery, db: Database) -> None:
    lang = await _get_lang(db, callback.from_user.id if callback.from_user else None)
    await callback.message.edit_text(t(lang, "instruction_title"), reply_markup=instruction_kb(lang))  # type: ignore[union-attr]
    await callback.answer()


@router.callback_query(F.data == "menu:connect")
async def cb_menu_connect(callback: CallbackQuery, db: Database) -> None:
    lang = await _get_lang(db, callback.from_user.id if callback.from_user else None)
    await callback.message.answer(t(lang, "connect_menu"), reply_markup=connect_kb(lang))  # type: ignore[union-attr]
    await callback.answer()


@router.callback_query(F.data.startswith("guide:"))
async def cb_guide(callback: CallbackQuery, db: Database) -> None:
    lang = await _get_lang(db, callback.from_user.id if callback.from_user else None)
    section = callback.data.split(":", 1)[1]
    key_map = {
        "private": "instruction_private",
        "group": "instruction_group",
        "hosting": "instruction_hosting",
        "notes": "instruction_notes",
    }
    key = key_map.get(section, "instruction_private")
    await callback.message.edit_text(t(lang, key), reply_markup=back_to_instruction_kb(lang))  # type: ignore[union-attr]
    await callback.answer()


@router.callback_query(F.data == "connect:by_id")
async def cb_connect_by_id(callback: CallbackQuery, db: Database, state: FSMContext) -> None:
    lang = await _get_lang(db, callback.from_user.id if callback.from_user else None)
    await state.set_state(ConnectStates.waiting_chat_id)
    await callback.message.answer(t(lang, "ask_chat_id"))  # type: ignore[union-attr]
    await callback.answer()


@router.callback_query(F.data == "back:main")
async def cb_back_main(callback: CallbackQuery, db: Database) -> None:
    lang = await _get_lang(db, callback.from_user.id if callback.from_user else None)
    try:
        await callback.message.edit_text(t(lang, "welcome"))  # type: ignore[union-attr]
    except Exception:
        pass
    await callback.message.answer(t(lang, "welcome"), reply_markup=main_menu_kb(lang))  # type: ignore[union-attr]
    await callback.answer()


@router.callback_query(F.data.startswith("unsub:"))
async def cb_unsub(callback: CallbackQuery, db: Database) -> None:
    if not callback.from_user:
        await callback.answer()
        return
    lang = await _get_lang(db, callback.from_user.id)
    try:
        chat_id = int(callback.data.split(":", 1)[1])
    except ValueError:
        await callback.answer("Invalid chat id", show_alert=True)
        return
    ok = await db.remove_subscription(callback.from_user.id, chat_id)
    if ok:
        await callback.answer("OK")
        await callback.message.answer(t(lang, "chat_disconnected", chat_id=chat_id), reply_markup=main_menu_kb(lang))  # type: ignore[union-attr]
    else:
        await callback.answer(t(lang, "chat_not_found"), show_alert=True)


@router.message(ConnectStates.waiting_chat_id)
async def state_connect_chat_id(message: Message, db: Database, state: FSMContext) -> None:
    if not message.from_user:
        await message.answer(t(LANG_RU, "unknown_user"))
        return
    lang = await _get_lang(db, message.from_user.id)
    text = (message.text or "").strip()
    if text.lower() == "/cancel":
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=main_menu_kb(lang))
        return
    try:
        chat_id = int(text)
    except ValueError:
        await message.answer(t(lang, "invalid_chat_id"))
        return

    await _connect_chat(message, db, message.from_user.id, chat_id)
    await state.clear()


# ----- Cache messages (for delete recovery) -----

@router.message(F.chat.type.in_({ChatType.GROUP, ChatType.SUPERGROUP, ChatType.PRIVATE}))
async def cache_regular_message(message: Message, db: Database) -> None:
    # Cache messages from chats so we can restore content on deletion events where possible.
    try:
        if message.from_user:
            await db.ensure_user(message.from_user.id, LANG_RU)
        stored = build_stored_message(message)
        if stored.content_type == "other" and not stored.text and not stored.caption and not stored.file_id:
            return
        await db.save_message(stored)
    except Exception:
        logging.exception("Failed to cache regular message")


@router.edited_message(F.chat.type.in_({ChatType.GROUP, ChatType.SUPERGROUP, ChatType.PRIVATE}))
async def cache_edited_message(message: Message, db: Database) -> None:
    try:
        stored = build_stored_message(message)
        await db.save_message(stored)
    except Exception:
        logging.exception("Failed to cache edited message")
