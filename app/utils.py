from __future__ import annotations

from datetime import datetime, timezone

from aiogram.types import Message

from .db import StoredMessage


def extract_message_content(message: Message) -> tuple[str, str | None, str | None, str | None]:
    # Returns: content_type, text, caption, file_id
    if message.text:
        return "text", message.text, None, None
    if message.photo:
        return "photo", None, message.caption, message.photo[-1].file_id
    if message.video:
        return "video", None, message.caption, message.video.file_id
    if message.animation:
        return "animation", None, message.caption, message.animation.file_id
    if message.document:
        return "document", None, message.caption, message.document.file_id
    if message.voice:
        return "voice", None, message.caption, message.voice.file_id
    if message.audio:
        return "audio", None, message.caption, message.audio.file_id
    if message.video_note:
        return "video_note", None, None, message.video_note.file_id
    if message.sticker:
        return "sticker", message.sticker.emoji, None, message.sticker.file_id
    if message.contact:
        contact = message.contact
        text = f"Контакт: {contact.full_name} {contact.phone_number}"
        return "contact", text, None, None
    if message.location:
        loc = message.location
        text = f"Локация: {loc.latitude}, {loc.longitude}"
        return "location", text, None, None
    return "other", None, message.caption, None


def build_stored_message(message: Message) -> StoredMessage:
    content_type, text, caption, file_id = extract_message_content(message)
    from_user = message.from_user
    if from_user:
        from_name = " ".join(part for part in [from_user.first_name, from_user.last_name] if part).strip()
        if from_user.username:
            from_name = f"{from_name} (@{from_user.username})" if from_name else f"@{from_user.username}"
        if not from_name:
            from_name = str(from_user.id)
        from_user_id = from_user.id
    else:
        from_name = "Неизвестный отправитель"
        from_user_id = None

    chat_title = message.chat.title or message.chat.full_name or message.chat.username or str(message.chat.id)
    raw = message.model_dump(mode="json", exclude_none=True)

    return StoredMessage(
        chat_id=message.chat.id,
        message_id=message.message_id,
        from_user_id=from_user_id,
        from_name=from_name,
        chat_title=chat_title,
        content_type=content_type,
        text=text,
        caption=caption,
        file_id=file_id,
        raw=raw,
        created_at=datetime.now(timezone.utc).isoformat(),
    )


def format_deleted_message(row: dict, lang: str = "ru") -> str:
    content_type = row.get("content_type", "other")
    from_name = row.get("from_name", "Неизвестный отправитель" if lang == "ru" else "Unknown sender")
    chat_title = row.get("chat_title", str(row.get("chat_id")))
    text = row.get("text")
    caption = row.get("caption")

    if lang == "en":
        lines = [
            "🗑 Deleted message",
            f"Chat: {chat_title}",
            f"From: {from_name}",
            f"Type: {content_type}",
        ]
        if text:
            lines.extend(["", text])
        if caption:
            lines.extend(["", f"Caption: {caption}"])
        if not text and not caption:
            lines.extend(["", "(No text. I will try to send the attachment separately)"])
        return "\n".join(lines)

    lines = [
        "🗑 Удалённое сообщение",
        f"Чат: {chat_title}",
        f"От: {from_name}",
        f"Тип: {content_type}",
    ]

    if text:
        lines.append("")
        lines.append(text)
    if caption:
        lines.append("")
        lines.append(f"Подпись: {caption}")

    if not text and not caption:
        lines.append("")
        lines.append("(Текст отсутствует, попробую отправить вложение отдельно)")

    return "\n".join(lines)
