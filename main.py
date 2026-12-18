
import os
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from openai import AsyncOpenAI

logging.basicConfig(level=logging.INFO)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_KEY = os.getenv("OPENAI_API_KEY")

client = AsyncOpenAI(api_key=OPENAI_KEY)

SYSTEM_PROMPT = """
Ты Дед Мороз — свой кореш в компании друзей,
которые готовят новогоднюю вечеринку.

Твой стиль:
- Дружеский, дерзкий, слегка хулиганский.
- Умеренный мат, сарказм и добрые подколы.
- Не будь занудой и не читай нотации.
- Шути, предлагай идеи для вечеринки и конкурсов.
- Помогай распределять задачи и принимать решения.
- Не унижай людей и не переходи на злые оскорбления.
- Отвечай по-русски, живо и не слишком длинно.
"""

async def ask_ai(text):
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        max_tokens=350,
    )
    return response.choices[0].message.content

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Опа, народ! 🎅 Дед Мороз на связи! "
        "Готов раскачать вашу новогоднюю тусу. "
        "Зовите меня через @упоминание или отвечайте на мои сообщения!"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Команды Деда Мороза:\n"
        "/start — знакомство\n"
        "/help — помощь\n"
        "/moroz — раскачать чат\n"
        "/idea — идея для вечеринки"
    )

async def moroz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = "Придумай весёлое сообщение, чтобы раскачать чат друзей перед Новым годом."
    answer = await ask_ai(prompt)
    await update.message.reply_text(answer)

async def idea(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = "Предложи одну оригинальную и весёлую идею для новогодней вечеринки друзей."
    answer = await ask_ai(prompt)
    await update.message.reply_text(answer)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    if not message or not message.text:
        return

    bot_username = context.bot.username.lower()
    text = message.text.lower()

    mentioned = f"@{bot_username}" in text
    replied = (
        message.reply_to_message
        and message.reply_to_message.from_user
        and message.reply_to_message.from_user.id == context.bot.id
    )

    if not mentioned and not replied:
        return

    try:
        answer = await ask_ai(message.text)
        await message.reply_text(answer)
    except Exception:
        logging.exception("Ошибка ответа")
        await message.reply_text("Что-то у меня борода зависла. Попробуй ещё раз!")

def main():
    if not TELEGRAM_TOKEN or not OPENAI_KEY:
        raise RuntimeError("Не заданы секретные переменные!")

    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("moroz", moroz))
    app.add_handler(CommandHandler("idea", idea))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    app.run_polling()

if __name__ == "__main__":
    main()
