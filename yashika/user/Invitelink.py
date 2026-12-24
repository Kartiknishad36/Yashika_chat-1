from pyrogram import filters
from pyrogram.types import Message
from yashika import yashika

# Used when STRING_SESSION userbot is active (plugins root yashika.user)
try:
    from yashika.userbot.userbot import Userbot as _UB
except Exception:
    _UB = None

# Placeholder — actual handlers bind to userbot client via plugins
async def invite_link_handler(client, message: Message):
    try:
        link = await client.export_chat_invite_link(message.chat.id)
        await message.reply_text(f"**Invite:** {link}")
    except Exception as e:
        await message.reply_text(f"Error: `{e}`")
