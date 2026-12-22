from pyrogram import filters
from pyrogram.types import Message
from yashika import yashika
from yashika.modules.chatbot import get_status

@yashika.on_message(filters.command(["repo", "source"]))
async def repo_cmd(_, m: Message):
    await m.reply_text("**Yashika Source**\nhttps://github.com/Kartiknishad36/Yashika_chat-1")

@yashika.on_message(filters.command(["pingme"]))
async def pingme(_, m: Message):
    await m.reply_text("I'm here 🌸")

@yashika.on_message(filters.command(["chatstatus"]))
async def chatstatus(_, m: Message):
    st = await get_status(m.chat.id)
    await m.reply_text(f"Chatbot: `{st}`")
