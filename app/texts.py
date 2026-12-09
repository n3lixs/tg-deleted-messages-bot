from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup


LANG_RU = "ru"
LANG_EN = "en"


def t(lang: str, key: str, **kwargs) -> str:
    data = TEXTS.get(key, {})
    text = data.get(lang) or data.get(LANG_RU) or key
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text


TEXTS: dict[str, dict[str, str]] = {
    "choose_language": {
        "ru": "Выберите язык / Choose language:",
        "en": "Choose language / Выберите язык:",
    },
    "language_set": {
        "ru": "✅ Язык установлен: Русский",
        "en": "✅ Language set: English",
    },
    "welcome": {
        "ru": (
            "👋 <b>Привет!</b>\n\n"
            "Я бот, который помогает сохранять <b>удалённые сообщения</b>.\n"
            "Если кто-то удалит сообщение, я пришлю тебе его содержимое (если успел сохранить).\n\n"
            "🧩 <b>Что я умею:</b>\n"
            "• Сохранять текст и медиа (фото, видео, документы, голосовые, стикеры и др.)\n"
            "• Присылать удалённые сообщения в личку\n"
            "• Работать с личными чатами через <b>Telegram Business</b>\n"
            "• Подключаться к группам/супергруппам командой /connect\n\n"
            "Выбери действие кнопками ниже 👇"
        ),
        "en": (
            "👋 <b>Hi!</b>\n\n"
            "I help you save <b>deleted messages</b>.\n"
            "If someone deletes a message, I can send you its saved content (if I saw it before deletion).\n\n"
            "🧩 <b>What I can do:</b>\n"
            "• Save text and media (photos, videos, documents, voice messages, stickers, etc.)\n"
            "• Send deleted messages to your DM\n"
            "• Work with private chats via <b>Telegram Business</b>\n"
            "• Connect to groups/supergroups with /connect\n\n"
            "Choose an action below 👇"
        ),
    },
    "menu_instruction": {"ru": "📘 Инструкция", "en": "📘 Setup guide"},
    "menu_connect": {"ru": "🔌 Подключить чат", "en": "🔌 Connect chat"},
    "menu_chats": {"ru": "📋 Мои чаты", "en": "📋 My chats"},
    "menu_status": {"ru": "⚙️ Статус", "en": "⚙️ Status"},
    "menu_language": {"ru": "🌐 Язык", "en": "🌐 Language"},
    "menu_help": {"ru": "ℹ️ Помощь", "en": "ℹ️ Help"},
    "menu_back": {"ru": "⬅️ Назад", "en": "⬅️ Back"},
    "menu_main": {"ru": "🏠 Главное меню", "en": "🏠 Main menu"},
    "help": {
        "ru": (
            "ℹ️ <b>Помощь</b>\n\n"
            "<b>Команды:</b>\n"
            "/start — запуск и меню\n"
            "/help — помощь\n"
            "/id — показать ваш ID и ID чата\n"
            "/connect — подключить текущую группу/супергруппу\n"
            "/connect &lt;chat_id&gt; — подключить чат по ID\n"
            "/disconnect &lt;chat_id&gt; — отключить чат\n"
            "/chats — список подключённых чатов\n"
            "/status — статус бота\n"
            "/language — сменить язык\n\n"
            "<b>Важно:</b>\n"
            "• Для обычных личных чатов Telegram Bot API не отдаёт события удаления. Для личек используй Telegram Business.\n"
            "• Бот может восстановить только сообщения, которые успел сохранить до удаления."
        ),
        "en": (
            "ℹ️ <b>Help</b>\n\n"
            "<b>Commands:</b>\n"
            "/start — start and menu\n"
            "/help — help\n"
            "/id — show your ID and current chat ID\n"
            "/connect — connect current group/supergroup\n"
            "/connect &lt;chat_id&gt; — connect chat by ID\n"
            "/disconnect &lt;chat_id&gt; — disconnect chat\n"
            "/chats — connected chats list\n"
            "/status — bot status\n"
            "/language — change language\n\n"
            "<b>Important:</b>\n"
            "• Telegram Bot API does not send delete events for ordinary private 1:1 chats. Use Telegram Business for private chats.\n"
            "• The bot can only restore messages it saved before deletion."
        ),
    },
    "instruction_title": {
        "ru": "📘 <b>Инструкция по подключению</b>\n\nВыберите нужный раздел:",
        "en": "📘 <b>Setup guide</b>\n\nChoose a section:",
    },
    "instruction_private": {
        "ru": (
            "👤 <b>Личные чаты (Telegram Business)</b>\n\n"
            "1) Открой Telegram Settings → <b>Telegram для бизнеса</b> → <b>Чат-боты</b> (Business Bots).\n"
            "2) Добавь этого бота.\n"
            "3) Выдай права на чтение сообщений (и доступ к чатам, который нужен для работы).\n"
            "4) Напиши боту в личку команду <b>/start</b>.\n"
            "5) Готово: бот будет кэшировать сообщения и присылать тебе удалённые.\n\n"
            "⚠️ Если у тебя нет раздела Telegram Business, этот режим может быть недоступен в твоём аккаунте/клиенте."
        ),
        "en": (
            "👤 <b>Private chats (Telegram Business)</b>\n\n"
            "1) Open Telegram Settings → <b>Telegram Business</b> → <b>Chatbots</b>.\n"
            "2) Add this bot.\n"
            "3) Grant message access permissions.\n"
            "4) Send <b>/start</b> to this bot in DM.\n"
            "5) Done: the bot will cache messages and send you deleted ones.\n\n"
            "⚠️ If Telegram Business is not available in your account/client, this mode may not be available."
        ),
    },
    "instruction_group": {
        "ru": (
            "👥 <b>Группы / супергруппы</b>\n\n"
            "1) Добавь бота в группу/супергруппу.\n"
            "2) Дай боту доступ к сообщениям (лучше сделать админом с правом читать сообщения).\n"
            "3) В группе отправь команду <b>/connect</b>.\n"
            "4) Бот начнёт сохранять сообщения и уведомит тебя при удалении (если Telegram пришлёт событие удаления).\n\n"
            "💡 Также можно подключить по ID из лички: <b>/connect -1001234567890</b>"
        ),
        "en": (
            "👥 <b>Groups / supergroups</b>\n\n"
            "1) Add the bot to a group/supergroup.\n"
            "2) Give it message access (admin with read access is best).\n"
            "3) Send <b>/connect</b> in that group.\n"
            "4) The bot will cache messages and notify you on deletion (when Telegram sends the delete update).\n\n"
            "💡 You can also connect by ID in DM: <b>/connect -1001234567890</b>"
        ),
    },
    "instruction_hosting": {
        "ru": (
            "☁️ <b>Хостинг (бесплатно)</b>\n\n"
            "Готовый вариант: <b>Render (Docker Web Service)</b>\n"
            "1) Загрузи проект в GitHub.\n"
            "2) Render → New + → Web Service → выбери репозиторий.\n"
            "3) Render обнаружит Dockerfile.\n"
            "4) Добавь переменные окружения:\n"
            "   • <code>BOT_TOKEN</code> = токен бота\n"
            "   • <code>DB_PATH</code> = <code>bot.db</code> (или путь на disk)\n"
            "   • <code>LOG_LEVEL</code> = <code>INFO</code>\n"
            "5) Deploy.\n\n"
            "✅ В проекте уже есть <code>Dockerfile</code> и health endpoint <code>/health</code> (для Render).\n"
            "⚠️ На бесплатном тарифе без диска база может сбрасываться после рестарта."
        ),
        "en": (
            "☁️ <b>Hosting (free)</b>\n\n"
            "Ready option: <b>Render (Docker Web Service)</b>\n"
            "1) Upload project to GitHub.\n"
            "2) Render → New + → Web Service → select repo.\n"
            "3) Render detects Dockerfile.\n"
            "4) Add env vars:\n"
            "   • <code>BOT_TOKEN</code> = bot token\n"
            "   • <code>DB_PATH</code> = <code>bot.db</code> (or disk path)\n"
            "   • <code>LOG_LEVEL</code> = <code>INFO</code>\n"
            "5) Deploy.\n\n"
            "✅ Project already includes <code>Dockerfile</code> and <code>/health</code> endpoint (for Render).\n"
            "⚠️ On free tier without disk, DB may reset on restart."
        ),
    },
    "instruction_notes": {
        "ru": (
            "⚠️ <b>Важные ограничения</b>\n\n"
            "• Бот сохраняет только те сообщения, которые увидел <b>до</b> удаления.\n"
            "• Если бот был выключен, сообщение не сохранится.\n"
            "• Для личных 1:1 чатов без Telegram Business Bot API не присылает delete-события.\n"
            "• В некоторых чатах/случаях Telegram может не прислать событие удаления.\n"
            "• Медиа пересылаются по file_id (если Telegram ещё отдаёт файл)."
        ),
        "en": (
            "⚠️ <b>Important limitations</b>\n\n"
            "• The bot can only save messages it saw <b>before</b> deletion.\n"
            "• If the bot was offline, it cannot save the message.\n"
            "• For ordinary private 1:1 chats, Bot API does not send delete events without Telegram Business.\n"
            "• In some chats/cases Telegram may not deliver deletion updates.\n"
            "• Media is re-sent by file_id (if Telegram still serves the file)."
        ),
    },
    "connect_menu": {
        "ru": "🔌 <b>Подключение чата</b>\n\nВыберите тип подключения:",
        "en": "🔌 <b>Connect a chat</b>\n\nChoose connection type:",
    },
    "connect_private_btn": {"ru": "👤 Личный чат (Business)", "en": "👤 Private chat (Business)"},
    "connect_group_btn": {"ru": "👥 Группа / супергруппа", "en": "👥 Group / supergroup"},
    "connect_by_id_btn": {"ru": "🔢 Подключить по chat_id", "en": "🔢 Connect by chat_id"},
    "ask_chat_id": {
        "ru": "Отправь chat_id чата (пример: <code>-1001234567890</code>).\nМожно отправить /cancel для отмены.",
        "en": "Send chat_id (example: <code>-1001234567890</code>).\nSend /cancel to abort.",
    },
    "cancelled": {"ru": "Ок, отменено.", "en": "Cancelled."},
    "invalid_chat_id": {
        "ru": "Некорректный chat_id. Нужен числовой ID, пример: <code>-1001234567890</code>",
        "en": "Invalid chat_id. Numeric ID required, example: <code>-1001234567890</code>",
    },
    "chat_connected": {
        "ru": "✅ Чат подключён.\nНазвание: <b>{title}</b>\nchat_id: <code>{chat_id}</code>",
        "en": "✅ Chat connected.\nTitle: <b>{title}</b>\nchat_id: <code>{chat_id}</code>",
    },
    "chat_disconnected": {
        "ru": "✅ Чат отключён: <code>{chat_id}</code>",
        "en": "✅ Chat disconnected: <code>{chat_id}</code>",
    },
    "chat_not_found": {
        "ru": "Чат не найден в списке подключённых.",
        "en": "Chat not found in connected list.",
    },
    "no_chats": {
        "ru": "Подключённых чатов пока нет.\nИспользуй раздел «Подключить чат» или команду /connect.",
        "en": "No connected chats yet.\nUse “Connect chat” section or /connect command.",
    },
    "chats_list_title": {"ru": "📋 <b>Подключённые чаты</b>", "en": "📋 <b>Connected chats</b>"},
    "status": {
        "ru": (
            "⚙️ <b>Статус</b>\n\n"
            "• Твой user_id: <code>{user_id}</code>\n"
            "• Язык: <b>{language}</b>\n"
            "• Business-подключений: <b>{business_count}</b>\n"
            "• Подключённых чатов (группы): <b>{subs_count}</b>\n"
            "• Сообщений в кэше: <b>{cached_count}</b>\n"
            "• Режим: <b>Polling</b>\n\n"
            "Бот работает и готов принимать события."
        ),
        "en": (
            "⚙️ <b>Status</b>\n\n"
            "• Your user_id: <code>{user_id}</code>\n"
            "• Language: <b>{language}</b>\n"
            "• Business connections: <b>{business_count}</b>\n"
            "• Connected chats (groups): <b>{subs_count}</b>\n"
            "• Cached messages: <b>{cached_count}</b>\n"
            "• Mode: <b>Polling</b>\n\n"
            "Bot is running and ready."
        ),
    },
    "id_info": {
        "ru": "Твой user_id: <code>{user_id}</code>\nchat_id этого чата: <code>{chat_id}</code>",
        "en": "Your user_id: <code>{user_id}</code>\nCurrent chat_id: <code>{chat_id}</code>",
    },
    "unknown_user": {"ru": "Не удалось определить пользователя.", "en": "Could not identify user."},
    "disconnect_usage": {
        "ru": "Использование: /disconnect <chat_id>",
        "en": "Usage: /disconnect <chat_id>",
    },
    "connect_usage": {
        "ru": "Использование: /connect <chat_id> (или отправь /connect внутри группы)",
        "en": "Usage: /connect <chat_id> (or send /connect inside a group)",
    },
}


def main_menu_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "menu_instruction")), KeyboardButton(text=t(lang, "menu_connect"))],
            [KeyboardButton(text=t(lang, "menu_chats")), KeyboardButton(text=t(lang, "menu_status"))],
            [KeyboardButton(text=t(lang, "menu_language")), KeyboardButton(text=t(lang, "menu_help"))],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие..." if lang == LANG_RU else "Choose an action...",
    )


def language_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
            ]
        ]
    )


def instruction_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "connect_private_btn"), callback_data="guide:private")],
            [InlineKeyboardButton(text=t(lang, "connect_group_btn"), callback_data="guide:group")],
            [InlineKeyboardButton(text=("☁️ Хостинг" if lang == LANG_RU else "☁️ Hosting"), callback_data="guide:hosting")],
            [InlineKeyboardButton(text=("⚠️ Ограничения" if lang == LANG_RU else "⚠️ Limitations"), callback_data="guide:notes")],
            [InlineKeyboardButton(text=t(lang, "menu_back"), callback_data="back:main")],
        ]
    )


def connect_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "connect_private_btn"), callback_data="guide:private")],
            [InlineKeyboardButton(text=t(lang, "connect_group_btn"), callback_data="guide:group")],
            [InlineKeyboardButton(text=t(lang, "connect_by_id_btn"), callback_data="connect:by_id")],
            [InlineKeyboardButton(text=t(lang, "menu_back"), callback_data="back:main")],
        ]
    )


def back_to_instruction_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "menu_back"), callback_data="menu:instruction")],
            [InlineKeyboardButton(text=t(lang, "menu_main"), callback_data="back:main")],
        ]
    )
