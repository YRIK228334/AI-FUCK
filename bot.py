import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
sys.stdout.reconfigure(encoding='utf-8')
from groq import Groq
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TELEGRAM_TOKEN = "8697361326:AAFQeJNZeacSRNv4_P_WWbT3i9XrNGystIQ"
GROQ_API_KEY = "gsk_5r6Ng758qowpZJdj05uDWGdyb3FYTmP7OQX3QR7Tn0JRvMhFED2TGROQ"

client = Groq(api_key=GROQ_API_KEY)
user_histories = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hello! Write your message!\n\n/reset - clear history")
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
        from groq import Groq

client = Groq()
completion = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
      {
        "role": "user",
        "content": ""
      }
    ],
    temperature=1,
    max_completion_tokens=8192,
    top_p=1,
    reasoning_effort="medium",
    stream=True,
    stop=None
)

for chunk in completion:
    print(chunk.choices[0].delta.content or "", end="")

        reply = response.choices[0].message.content
        user_histories[user_id].append({"role": "assistant", "content": reply})
        await update.message.reply_text(reply)
    except Exception as e:
    err = str(e).encode('utf-8', errors='replace').decode('ascii', errors='replace')
    await update.message.reply_text(f"Error: {err}")

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_histories[update.message.chat_id] = []
    await update.message.reply_text("History cleared!")

app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("reset", reset))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
print("Bot loaded! ✅")
app.run_polling()
