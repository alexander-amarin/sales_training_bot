# bot.py
# Telegram bot logic: command and message handlers.

import os

from telegram import ReplyKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from ai import get_ai_response
from analytics import generate_report
from config import TELEGRAM_TOKEN
from voice import transcribe_voice, text_to_speech

# In-memory session storage:
# {user_id: {"difficulty": int, "history": [conversation messages]}}
sessions = {}

# Main menu keyboard shown after /start.
MAIN_MENU = ReplyKeyboardMarkup(
    [
        ["🎯 Начать тренировку"],
        ["⚙️ Выбрать уровень"],
        ["📊 Получить отчет"],
    ],
    resize_keyboard=True,
)

# Level selection keyboard.
LEVEL_MENU = ReplyKeyboardMarkup(
    [
        ["🟢 Level 1", "🟡 Level 2"],
        ["🟠 Level 3", "🔴 Level 4"],
        ["⬅️ Назад"],
    ],
    resize_keyboard=True,
)

# Map level button labels to difficulty numbers.
LEVEL_BUTTONS = {
    "🟢 Level 1": 1,
    "🟡 Level 2": 2,
    "🟠 Level 3": 3,
    "🔴 Level 4": 4,
}


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🏠 Добро пожаловать в AI Sales Trainer\n\n"
        "Здесь вы можете тренировать навыки телефонных продаж в сфере "
        "недвижимости.\n\n"
        "Выберите действие ниже 👇",
        reply_markup=MAIN_MENU,
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_message = update.message.text

    # UI button routing — handled before AI logic.
    if user_message == "🎯 Начать тренировку":
        await update.message.reply_text(
            "Тренировка началась. Начните разговор с клиентом."
        )
        return

    if user_message == "⚙️ Выбрать уровень":
        await update.message.reply_text(
            "Выберите уровень сложности",
            reply_markup=LEVEL_MENU,
        )
        return

    if user_message == "📊 Получить отчет":
        session = sessions.get(user_id)
        if not session or not session["history"]:
            await update.message.reply_text(
                "❌ Нет данных для анализа.\n"
                "Сначала проведите тренировочный диалог."
            )
            return

        await update.message.reply_text("📊 Анализирую диалог...")
        report = await generate_report(session["history"])
        await update.message.reply_text(report)

        # Close the training session — reset history, keep difficulty.
        session["history"] = []
        await update.message.reply_text(
            "✅ Тренировка завершена.\n\n"
            "Для новой тренировки нажмите «🎯 Начать тренировку» "
            "или выберите другой уровень."
        )
        return

    if user_message in LEVEL_BUTTONS:
        if user_id not in sessions:
            sessions[user_id] = {"difficulty": 1, "history": []}

        level = LEVEL_BUTTONS[user_message]
        sessions[user_id]["difficulty"] = level
        sessions[user_id]["history"] = []

        await update.message.reply_text(
            f"✅ Уровень сложности установлен: {level}\n\n"
            "🎯 Тренировка началась. Начните разговор с клиентом.",
            reply_markup=MAIN_MENU,
        )
        return

    if user_message == "⬅️ Назад":
        await update.message.reply_text(
            "Главное меню",
            reply_markup=MAIN_MENU,
        )
        return

    if user_id not in sessions:
        sessions[user_id] = {"difficulty": 1, "history": []}

    session = sessions[user_id]

    session["history"].append({"role": "user", "content": user_message})
    session["history"] = session["history"][-10:]

    ai_response = await get_ai_response(session["history"], session["difficulty"])

    session["history"].append({"role": "assistant", "content": ai_response})
    session["history"] = session["history"][-10:]

    await update.message.reply_text(ai_response)


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🎤 Обрабатываю голосовое сообщение...")

    user_id = update.effective_user.id
    voice_path = f"temp_voice_{user_id}.ogg"
    audio_path = f"reply_audio_{user_id}.mp3"

    try:
        voice = update.message.voice
        file = await context.bot.get_file(voice.file_id)
        await file.download_to_drive(voice_path)

        recognized_text = await transcribe_voice(voice_path)

        if not recognized_text:
            await update.message.reply_text("❌ Не удалось распознать голос")
            return

        if user_id not in sessions:
            sessions[user_id] = {"difficulty": 1, "history": []}

        session = sessions[user_id]

        session["history"].append({"role": "user", "content": recognized_text})
        session["history"] = session["history"][-10:]

        ai_response = await get_ai_response(
            session["history"], session["difficulty"]
        )

        session["history"].append({"role": "assistant", "content": ai_response})
        session["history"] = session["history"][-10:]

        await text_to_speech(ai_response, audio_path)

        if not os.path.exists(audio_path):
            await update.message.reply_text("❌ Ошибка генерации аудио")
            return

        with open(audio_path, "rb") as audio:
            await update.message.reply_audio(audio)
    except Exception as e:
        print(f"Voice Handler Error: {e}")
        await update.message.reply_text(
            "❌ Ошибка обработки голосового сообщения"
        )
    finally:
        if os.path.exists(voice_path):
            os.remove(voice_path)

        if os.path.exists(audio_path):
            os.remove(audio_path)


def create_application() -> Application:
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )
    application.add_handler(MessageHandler(filters.VOICE, handle_voice))

    return application
