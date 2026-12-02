
import json
import os
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

from dotenv import load_dotenv
load_dotenv()

# Токен Telegram-бота
TOKEN = os.environ.get('TOKEN')

# Словарь для хранения профилей
user_data = {}

# Пять параметров профиля
questions = [
    "Как тебя зовут?",
    "Какой твой любимый цвет?",
    "Какое твоё любимое аниме?",
    "Какое твоё любимое животное?",
    "Какое у тебя хобби?"
]

fields = ["name", "color", "anime", "animal", "hobby"]


# Загрузка данных из JSON
def load_data():
    global user_data

    if os.path.exists("user.json"):
        with open("user.json", "r", encoding="utf-8") as file:
            user_data = json.load(file)


# Сохранение данных в JSON
def save_data():
    with open("user.json", "w", encoding="utf-8") as file:
        json.dump(user_data, file, ensure_ascii=False, indent=4)


# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)

    user_data[user_id] = {}
    context.user_data["step"] = 0

    await update.message.reply_text(
        "Привет! Давай создадим твой профиль.\n\n"
        + questions[0]
    )


# Обработка ответов пользователя
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)

    if "step" not in context.user_data:
        await update.message.reply_text(
            "Напиши /start, чтобы создать профиль."
        )
        return

    step = context.user_data["step"]

    # Сохраняем ответ
    user_data[user_id][fields[step]] = update.message.text

    # Переходим к следующему вопросу
    step += 1
    context.user_data["step"] = step

    if step < len(questions):
        await update.message.reply_text(questions[step])

    else:
        save_data()
        context.user_data.pop("step", None)

        await update.message.reply_text(
            "Отлично! Твой профиль сохранён! 🎉\n"
            "Напиши /profile, чтобы посмотреть его."
        )


# Команда /profile
async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)

    if user_id not in user_data or not user_data[user_id]:
        await update.message.reply_text(
            "Профиль пока не создан. Напиши /start."
        )
        return

    data = user_data[user_id]

    text = (
        "👤 ТВОЙ ПРОФИЛЬ\n\n"
        f"Имя: {data.get('name', 'Не указано')}\n"
        f"Цвет: {data.get('color', 'Не указан')}\n"
        f"Аниме: {data.get('anime', 'Не указано')}\n"
        f"Животное: {data.get('animal', 'Не указано')}\n"
        f"Хобби: {data.get('hobby', 'Не указано')}"
    )

    await update.message.reply_text(text)


# Команда /help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Доступные команды:\n\n"
        "/start — создать профиль\n"
        "/profile — посмотреть профиль\n"
        "/help — помощь"
    )


# Запуск бота
def main():
    load_data()

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(CommandHandler("help", help_command))

    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    print("Бот запущен!")

    app.run_polling()


if __name__ == "__main__":
    main()
