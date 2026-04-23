import sys
import io
import requests
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from groq import Groq
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TELEGRAM_TOKEN = "8697361326:AAFQeJNZeacSRNv4_P_WWbT3i9XrNGystIQ"
GROQ_API_KEY = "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"
TOGETHER_API_KEY = "tgp_v1_oVEAls85YCAUvlmqSJ7ifEhjxv6adAwgPWzAQBe6fUo"

client = Groq(api_key=GROQ_API_KEY)
user_histories = {}

# Главное меню
main_menu = ReplyKeyboardMarkup(
    [
        [KeyboardButton("🎨 Сгенерировать картинку")],
        [KeyboardButton("🔄 Сбросить историю"), KeyboardButton("ℹ️ Помощь")],
    ],
    resize_keyboard=True
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я готов к работе 👋",
        reply_markup=main_menu
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.chat_id
    user_text = update.message.text

    # Обработка кнопок меню
    if user_text == "🔄 Сбросить историю":
        user_histories[user_id] = []
        await update.message.reply_text("История очищена! ✅", reply_markup=main_menu)
        return

    if user_text == "ℹ️ Помощь":
        await update.message.reply_text(
            "Просто напиши мне сообщение — отвечу!\n\n"
            "🎨 Сгенерировать картинку — напиши промпт на английском\n"
            "🔄 Сбросить историю — очистить контекст",
            reply_markup=main_menu
        )
        return

    if user_text == "🎨 Сгенерировать картинку":
        await update.message.reply_text("Напиши промпт для картинки на английском, например:\n\n`cat in space, realistic`", reply_markup=main_menu)
        context.user_data["waiting_image"] = True
        return

    # Если ждём промпт для картинки
    if context.user_data.get("waiting_image"):
        context.user_data["waiting_image"] = False
        await context.bot.send_chat_action(chat_id=user_id, action="upload_photo")
        try:
            response = requests.post(
                "https://api.together.xyz/v1/images/generations",
                headers={
                    "Authorization": f"Bearer {TOGETHER_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "black-forest-labs/FLUX.1-schnell-Free",
                    "prompt": user_text,
                    "n": 1,
                    "width": 1024,
                    "height": 1024,
                }
            )
            image_url = response.json()["data"][0]["url"]
            await update.message.reply_photo(photo=image_url, caption=f"🎨 {user_text}", reply_markup=main_menu)
        except Exception as e:
            await update.message.reply_text(f"Ошибка: {e}", reply_markup=main_menu)
        return

    # Обычный чат с AI
    if user_id not in user_histories:
        user_histories[user_id] = []

    await context.bot.send_chat_action(chat_id=user_id, action="typing")

    try:
        user_histories[user_id].append({"role": "user", "content": user_text})
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=user_histories[user_id],
            max_tokens=1000,
        )
        reply = response.choices[0].message.content
        user_histories[user_id].append({"role": "assistant", "content": reply})
        await update.message.reply_text(reply, reply_markup=main_menu)

    except Exception as e:
        err = str(e).encode('utf-8', errors='replace').decode('ascii', errors='replace')
        await update.message.reply_text(f"Error: {err}", reply_markup=main_menu)

if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()
