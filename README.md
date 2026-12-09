# Telegram Deleted Messages Bot (aiogram)

Готовый бот, который сохраняет сообщения и присылает тебе содержимое удалённого сообщения (если успел его сохранить до удаления).

## Что уже сделано
- ✅ Приветствие при `/start`
- ✅ Меню с кнопками
- ✅ Выбор языка (RU / EN)
- ✅ Инструкция по подключению (личные чаты / группы / хостинг / ограничения)
- ✅ Подключение к чату (`/connect`, `/connect <chat_id>`, кнопка в меню)
- ✅ Список подключённых чатов (`/chats`)
- ✅ Статус (`/status`)
- ✅ Сохранение сообщений в SQLite
- ✅ Поддержка Telegram Business для личных чатов (удалённые сообщения)
- ✅ Обработка удалений в группах/каналах (когда Telegram присылает update)
- ✅ Dockerfile + health endpoint `/health` для бесплатного хостинга

## Как это работает (важно)
### Личные чаты (1:1)
Обычный Bot API **не даёт** ботам события удаления в личных чатах. Поэтому для личек используется **Telegram Business**.

Нужно:
1. Написать боту `/start`
2. Telegram → Настройки → **Telegram для бизнеса** → **Чат-боты**
3. Добавить этого бота
4. Выдать права на чтение сообщений
5. Бот будет сохранять сообщения и присылать удалённые

### Группы / супергруппы
1. Добавь бота в группу
2. Дай доступ к сообщениям (лучше админ)
3. Напиши в группе `/connect`
4. Бот сохранит чат в подписки и будет присылать удалённые сообщения (если Telegram пришлёт событие удаления)

## Команды
- `/start` — запуск, выбор языка, меню
- `/help` — помощь
- `/id` — показать твой ID и ID чата
- `/connect` — подключить текущую группу / открыть меню подключения
- `/connect <chat_id>` — подключить чат по ID
- `/disconnect <chat_id>` — отключить чат
- `/chats` — список подключённых чатов
- `/status` — статус
- `/language` — сменить язык
- `/cancel` — отмена ввода chat_id

## Локальный запуск (Windows PowerShell)
```powershell
cd "C:\Users\n7bii\Documents\Проект по умолчанию\tg_deleted_bot"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## Переменные окружения
`.env`:
```env
BOT_TOKEN=...
DB_PATH=bot.db
LOG_LEVEL=INFO
```

## Бесплатный хостинг (рекомендация: Render Docker Web Service)
Проект уже готов к деплою на Render (есть `Dockerfile` и health endpoint).

### Шаги
1. Создай GitHub репозиторий и залей туда содержимое папки `tg_deleted_bot`
2. Открой Render → **New +** → **Web Service**
3. Подключи репозиторий
4. Render определит `Dockerfile`
5. Добавь Environment Variables:
   - `BOT_TOKEN` = токен твоего бота
   - `DB_PATH` = `bot.db` (или `/var/data/bot.db` если подключишь Persistent Disk)
   - `LOG_LEVEL` = `INFO`
6. Нажми Deploy

### Важно про бесплатный тариф
- Без Persistent Disk файл `bot.db` может пропадать после рестарта/пересборки.
- Для постоянного хранения подключи диск и укажи путь в `DB_PATH`.

## Запуск на других хостингах (Docker)
Подойдёт любой хостинг с Docker/контейнером:
- Build: по `Dockerfile`
- Env: `BOT_TOKEN`, `DB_PATH`, `LOG_LEVEL`
- `PORT` даёт платформа автоматически (health endpoint уже есть)

## Структура
```text
app/
  business_handlers.py   # Telegram Business (личные чаты, удалённые сообщения)
  deleted_handlers.py    # Удаления в обычных чатах (если update приходит)
  handlers.py            # Команды, меню, кнопки, подключение чатов
  texts.py               # Тексты RU/EN и клавиатуры
  db.py                  # SQLite
  utils.py               # Парсинг и форматирование сообщений
  config.py              # Настройки
main.py                  # Запуск polling + health server
Dockerfile
Procfile
requirements.txt
```

## Ограничения
- Бот может восстановить только сообщения, которые увидел и сохранил заранее.
- Если бот был офлайн — сообщение не сохранится.
- В обычных личных чатах без Telegram Business удалённые сообщения не отслеживаются через Bot API.

