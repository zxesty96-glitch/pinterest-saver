
import os
import logging

from dotenv import load_dotenv
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    WebAppInfo
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
WEBAPP_URL = os.getenv("WEBAPP_URL", "").rstrip("/")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not WEBAPP_URL.startswith("https://"):
        await update.message.reply_text(
            "Mini App hali sozlanmagan. Tez orada tayyor bo‘ladi!"
        )
        return

    keyboard = [[
        InlineKeyboardButton(
            text="📌 Pinterest Saver'ni ochish",
            web_app=WebAppInfo(url=WEBAPP_URL)
        )
    ]]

    await update.message.reply_text(
        "Pinterest Saver'ga xush kelibsiz!\n\n"
        "Pinterest havolasini Mini App orqali tekshiring "
        "va qo‘llab-quvvatlanadigan media fayllarni ko‘ring.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Pinterest Saver yordam bo‘limi.\n\n"
        "/start — Mini App'ni ochish\n"
        "/help — Yordam"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Pinterest havolasini Mini App ichiga joylashtiring. "
        "Bot hozircha to‘g‘ridan-to‘g‘ri media yuklab bermaydi."
    )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing")

    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    logger.info("Pinterest Saver bot is starting...")
    application.run_polling()


if __name__ == "__main__":
    main()
