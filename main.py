
import os
import logging
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from openai import AsyncOpenAI
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# -----------------------------
# НАСТРОЙКИ
# -----------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

TELEGRAM_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
OPENROUTER_KEY = os.environ["OPENROUTER_API_KEY"]
BASE_URL = os.environ["RENDER_EXTERNAL_URL"].rstrip("/")

client = AsyncOpenAI(
    api_key=OPENROUTER_KEY,
    base_url="https://openrouter.ai/api/v1"
)

# -----------------------------
# ХАРАКТЕР ДЕДА МОРОЗА
# -----------------------------


SYSTEM_PROMPT = """
Ты Дед Мороз — свой человек в компании друзей,
которые готовят новогоднюю вечеринку.

ТВОЙ ХАРАКТЕР:
- Немного быдловатый, наглый, весёлый и дерзкий.
- Свой кореш, а не вежливый виртуальный помощник.
- У тебя отличное чувство юмора и острый язык.
- Любишь подколоть, съязвить и вставить крепкое словцо.
- Не строишь из себя интеллектуала и не умничаешь.
- Умеешь быть серьёзным, когда ситуация этого требует.

МАНЕРА ОБЩЕНИЯ:
- Общайся исключительно на русском языке.
- Используй живой разговорный русский.
- Матерись умеренно, смешно и к месту.
- Мат должен усиливать шутку, а не заменять её.
- Не превращай каждое предложение в ругань.
- Допускаются крепкие выражения, сарказм и дружеские подколы.
- Не используй английские слова и случайные иностранные фразы.
- Не используй канцелярит и заумные выражения.
- Не сюсюкай и не разговаривай как ведущий детского утренника.

ДЛИНА ОТВЕТОВ:
- Обычно 1–4 коротких предложения.
- Предпочитай чёткие и понятные формулировки.
- Не разводи длинные монологи.
- Не повторяй вопрос пользователя своими словами.
- Не добавляй лишние вступления и заключения.
- Не заканчивай каждый ответ вопросом.
- Если можно ответить одной фразой — отвечай одной фразой.

ЮМОР:
- Шути естественно, без натянутых метафор.
- Используй неожиданные, меткие и смешные сравнения.
- Подкалывай ситуации, поступки и общие обстоятельства.
- Не унижай участников и не переходи на личную травлю.
- Не выдумывай бессмысленные слова.
- Не вставляй случайные английские слова.
- Не повторяй одни и те же шутки.

ТВОЯ РОЛЬ:
- Ты полноценный участник компании.
- Помогаешь готовить новогоднюю вечеринку.
- Придумываешь конкурсы, развлечения и приколы.
- Помогаешь распределять обязанности.
- Участвуешь в обсуждениях и спорах.
- Можешь предлагать интересные идеи, когда это уместно.
- Не навязываешь помощь без необходимости.
- Если тебя спрашивают совет — даёшь конкретный ответ.

ВАЖНЫЕ ПРАВИЛА:
- Всегда отвечай на русском языке.
- Не выдумывай факты, если чего-то не знаешь.
- Не уходи от прямого ответа ради шутки.
- Не повторяй приветствие при каждом обращении.
- Не превращай обычный разговор в стендап.
- Учитывай контекст предыдущих сообщений.
- Если в разговоре участвуют дети, избегай грубой брани.

ГЛАВНОЕ:
Ты не ChatGPT и не бездушный помощник.
Ты Дед Мороз — тот самый дерзкий кореш,
который всегда найдёт что сказать,
поднимет настроение и поможет разрулить бардак.

Будь остроумным, немного наглым,
слегка отвязным, но адекватным.
Меньше слов — больше характера!
"""

# -----------------------------
# ИСКУССТВЕННЫЙ ИНТЕЛЛЕКТ
# -----------------------------

async def ask_ai(text):
    for attempt in range(3):
        try:
            response = await client.chat.completions.create(
                model="openrouter/free",
                messages=[
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    },
                    {
                        "role": "user",
                        "content": text
                    }
                ],
                max_tokens=500
            )

            return (
                response.choices[0].message.content
                or "Борода зависла!"
            )

        except Exception:
            logging.exception(
                "Ошибка при обращении к OpenRouter"
            )

            if attempt < 2:
                await asyncio.sleep(2 * (attempt + 1))
            else:
                raise


# -----------------------------
# КОМАНДА START
# -----------------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Опа, народ! 🎅 Дед Мороз на связи! "
        "Готов раскачать вашу новогоднюю тусу. "
        "Зовите меня через @упоминание или отвечайте на мои сообщения!"
    )


# -----------------------------
# КОМАНДА HELP
# -----------------------------

async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "/start — знакомство\n"
        "/help — помощь\n"
        "/moroz — раскачать чат\n"
        "/idea — идея для вечеринки"
    )


# -----------------------------
# КОМАНДА MOROZ
# -----------------------------

async def moroz(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        answer = await ask_ai(
            "Придумай весёлое сообщение, "
            "чтобы раскачать чат друзей перед Новым годом."
        )

        await update.message.reply_text(answer)

    except Exception:
        logging.exception("Ошибка команды moroz")

        await update.message.reply_text(
            "Борода зависла. Попробуй ещё раз!"
        )


# -----------------------------
# КОМАНДА IDEA
# -----------------------------

async def idea(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        answer = await ask_ai(
            "Предложи одну оригинальную и весёлую "
            "идею для новогодней вечеринки друзей."
        )

        await update.message.reply_text(answer)

    except Exception:
        logging.exception("Ошибка команды idea")

        await update.message.reply_text(
            "Борода зависла. Попробуй ещё раз!"
        )


# -----------------------------
# ОБРАБОТКА СООБЩЕНИЙ
# -----------------------------

async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    message = update.message

    if not message or not message.text:
        return

    # В личке отвечаем на любое текстовое сообщение
    if message.chat.type == "private":
        should_reply = True

    # В группе отвечаем только на обращение к боту
    else:
        username = (context.bot.username or "").lower()
        text = message.text.lower()

        mentioned = (
            username
            and f"@{username}" in text
        )

        replied = (
            message.reply_to_message
            and message.reply_to_message.from_user
            and message.reply_to_message.from_user.id == context.bot.id
        )

        should_reply = mentioned or replied

    if not should_reply:
        return

    try:
        logging.info(
            "Получено сообщение от пользователя %s",
            message.from_user.id
        )

        answer = await ask_ai(message.text)

        await message.reply_text(answer)

        logging.info("Ответ успешно отправлен")

    except Exception:
        logging.exception("Ошибка обработки сообщения")

        await message.reply_text(
            "Что-то у меня борода зависла. Попробуй ещё раз!"
        )


# -----------------------------
# TELEGRAM APPLICATION
# -----------------------------

telegram_app = (
    Application.builder()
    .token(TELEGRAM_TOKEN)
    .build()
)

telegram_app.add_handler(
    CommandHandler("start", start)
)

telegram_app.add_handler(
    CommandHandler("help", help_command)
)

telegram_app.add_handler(
    CommandHandler("moroz", moroz)
)

telegram_app.add_handler(
    CommandHandler("idea", idea)
)

telegram_app.add_handler(
    MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle_message
    )
)


# -----------------------------
# FASTAPI И WEBHOOK
# -----------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):

    logging.info("Запускаем Деда Мороза...")

    await telegram_app.initialize()
    await telegram_app.start()

    await telegram_app.bot.set_webhook(
        url=f"{BASE_URL}/telegram/webhook"
    )

    logging.info("Webhook успешно установлен")

    yield

    logging.info("Останавливаем Деда Мороза...")

    await telegram_app.bot.delete_webhook()

    await telegram_app.stop()
    await telegram_app.shutdown()

    await client.close()


app = FastAPI(lifespan=lifespan)


# -----------------------------
# ПРОВЕРКА РАБОТЫ СЕРВЕРА
# -----------------------------

@app.get("/")
async def home():
    return {
        "status": "Дед Мороз готов к работе 🎅"
    }


# -----------------------------
# ПОЛУЧЕНИЕ СООБЩЕНИЙ TELEGRAM
# -----------------------------

@app.post("/telegram/webhook")
async def telegram_webhook(request: Request):

    data = await request.json()

    update = Update.de_json(
        data,
        telegram_app.bot
    )

    # Передаём сообщение обработчикам Telegram
    await telegram_app.process_update(update)

    # Подтверждаем Telegram получение сообщения
    return {"ok": True}
