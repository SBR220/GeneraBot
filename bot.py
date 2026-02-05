import os
import re
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# ================= CONFIG =================
BOT_TOKEN = "8180113812:AAELxzPvAj79t6o9Zna-VS5_j_FPTOrxYNs"
CHANNEL_ID = "@tutor_mpsc"
# =========================================


QUESTION_REGEX = re.compile(
    r"Q\.\s*(.*?)\n"
    r"A\)\s*(.*?)\n"
    r"B\)\s*(.*?)\n"
    r"C\)\s*(.*?)\n"
    r"D\)\s*(.*?)\n"
    r"Answer:\s*([A-D])"
    r"(?:\nExplanation:\s*(.*?))?(?:\n\n|$)",
    re.S
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📘 Send questions or TXT file.\n\n"
        "Explanation line is OPTIONAL.\n"
        "Use /start to see format."
    )


async def send_polls(context, text):
    matches = QUESTION_REGEX.findall(text)
    success = False
    qno = 1

    for q, a, b, c, d, ans, exp in matches:
        correct_index = ord(ans) - 65

        explanation_text = None
        if exp:
            explanation_text = exp.strip()[:200]

        await context.bot.send_poll(
            chat_id=CHANNEL_ID,
            question=f"Q.{qno}. {q.strip()}",
            options=[a.strip(), b.strip(), c.strip(), d.strip()],
            type="quiz",
            correct_option_id=correct_index,
            is_anonymous=True,
            explanation=explanation_text
        )

        qno += 1
        success = True

    return success


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await send_polls(context, update.message.text):
        await update.message.reply_text("✅ Quiz posted in channel.")
    else:
        await update.message.reply_text("❌ Format error. Use /start.")


async def handle_txt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    file = await update.message.document.get_file()
    path = "questions.txt"
    await file.download_to_drive(path)

    with open(path, encoding="utf-8") as f:
        text = f.read()

    os.remove(path)

    if await send_polls(context, text):
        await update.message.reply_text("✅ TXT quiz posted.")
    else:
        await update.message.reply_text("❌ No valid questions found.")


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_handler(MessageHandler(filters.Document.TEXT, handle_txt))

    print("🤖 Bot running...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()