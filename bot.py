import sys
import io
import requests
import base64
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from groq import Groq
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TELEGRAM_TOKEN = "8697361326:AAFQeJNZeacSRNv4_P_WWbT3i9XrNGystIQ"
GROQ_API_KEY = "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"
TOGETHER_API_KEY = "tgp_v1_oVEAls85YCAUvlmqSJ7ifEhjxv6adAwgPWzAQBe6fUo"

client = Groq(api_key=GROQ_API_KEY)
user_histories = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hello! Write your message!\n\n/reset - clear history\n/image <prompt> - generate image")

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.chat_id
    user_histories[user_id] = []
    await update.message.reply_text("History cleared!")

async def generate_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = " ".join(context.args)
    if not prompt:
        await update.message.reply_text("Напиши промпт: /image cat in space")
        return

    await context.bot.send_chat_action(chat_id=update.message.chat_id, action="upload_photo")

    try:
        response = requests.post(
            "https://api.together.xyz/v1/images/generations",
            headers={
                "Authorization": f"Bearer {TOGETHER_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "black-forest-labs/FLUX.1-schnell-Free",
                "prompt": prompt,
                "n": 1,
                "width": 1024,
                "height": 1024,
            }
        )
        data = response.json()
        image_url = data["data"][0]["url"]
        await update.message.reply_photo(photo=image_url, caption=f"🎨 {prompt}")

    except Exception as e:
        await update.message.reply_text(f"Ошибка генерации: {e}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.chat_id
    user_text = update.message.text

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
        await update.message.reply_text(reply)

    except Exception as e:
        err = str(e).encode('utf-8', errors='replace').decode('ascii', errors='replace')
        await update.message.reply_text(f"Error: {err}")

if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(CommandHandler("image", generate_image))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()
