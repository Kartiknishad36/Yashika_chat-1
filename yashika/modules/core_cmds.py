"""Core commands — pure Pyrogram fallback."""
from datetime import datetime
from pyrogram import Client, filters
from pyrogram.types import Message
from yashika import LOGGER, yashika

@yashika.on_message(filters.command(["start", "aistart"]) & filters.private, group=1)
async def core_start_private(client: Client, message: Message):
    try:
        await message.reply_text(
            f"**Hey {message.from_user.mention}**\n\n"
            f"Main online hoon ✅\nBot: {yashika.mention}\n\n"
            f"Commands: /help /ping /chatbot /id"
        )
    except Exception as e:
        LOGGER.error(f"core_start: {e}")

@yashika.on_message(filters.command(["ping", "alive"]), group=1)
async def core_ping(client: Client, message: Message):
    start = datetime.now()
    m = await message.reply_text("ᴘɪɴɢɪɴɢ...")
    ms = (datetime.now() - start).microseconds / 1000
    try:
        await m.edit_text(f"**Pong!** `{ms:.0f}` ms\nBot alive ✅")
    except Exception:
        await message.reply_text(f"**Pong!** `{ms:.0f}` ms")
