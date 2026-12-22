from pyrogram import filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from yashika import yashika

@yashika.on_message(filters.command(["credit", "credits", "about", "owner"]))
async def credit_cmd(_, m: Message):
    text = (
        "**🌸 Yashika Chat Bot**\n\n"
        "Advanced AI chatbot built with **Pyrogram**.\n"
        "Features: auto-chat, admin tools, AI, fun, AFK.\n\n"
        "📢 Updates: [Murda_1](https://t.me/Murda_1)\n"
        "Repo: [Yashika_chat-1](https://github.com/Kartiknishad36/Yashika_chat-1)"
    )
    await m.reply_text(
        text,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("📢 Channel", url="https://t.me/Murda_1")]]
        ),
    )
