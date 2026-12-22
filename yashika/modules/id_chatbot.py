from pyrogram import filters
from pyrogram.types import Message
from config import OWNER_ID
from yashika import yashika

@yashika.on_message(filters.command(["idclone", "userbot", "string"]) & filters.user(OWNER_ID))
async def idclone_help(_, m: Message):
    await m.reply_text(
        "**ID Chatbot / Userbot**\n\n"
        "String session based userbot needs separate process.\n"
        "Set `STRING_SESSION` in env and restart for userbot features."
    )
