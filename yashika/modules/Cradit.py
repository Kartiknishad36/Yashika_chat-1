from pyrogram import filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from yashika import yashika

@yashika.on_message(filters.command(["credit", "credits", "about"]))
async def credit_cmd(_, m: Message):
    text = (
        "**🌸 Yashika Chat Bot**\n\n"
        "Full feature AI chatbot (Shizu-style modules).\n"
        "Pyrogram · MongoDB · Railway ready\n\n"
        "📢 [Murda_1](https://t.me/Murda_1)\n"
        "📦 [Repo](https://github.com/Kartiknishad36/Yashika_chat-1)"
    )
    await m.reply_text(
        text,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("📢 Channel", url="https://t.me/Murda_1")]]
        ),
    )
