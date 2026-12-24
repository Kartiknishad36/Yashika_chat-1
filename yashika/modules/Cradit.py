from pyrogram import filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from yashika import yashika

@yashika.on_message(filters.command(["credit", "credits", "about"]))
async def credit_cmd(_, m: Message):
    text = (
        "**🌸 Yashika Chat Bot**\n\n"
        "Own AI chatbot — Pyrogram + MongoDB.\n"
        "Made for **Yashika**.\n\n"
        "📢 [Updates](https://t.me/Murda_1)\n"
        "📦 [Repo](https://github.com/Kartiknishad36/Yashika_chat-1)"
    )
    await m.reply_text(
        text,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("📢 Channel", url="https://t.me/Murda_1")]]
        ),
    )
