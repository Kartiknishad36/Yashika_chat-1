from pyrogram import Client, filters
from pyrogram.types import Message
from yashika import yashika, db

status_db = db.chatbot_status if db is not None else None

@yashika.on_message(filters.command("status"))
async def status_command(client: Client, message: Message):
    chat_id = message.chat.id
    if status_db is None:
        return await message.reply("DB not connected.")
    chat_status = await status_db.find_one({"chat_id": chat_id})
    if chat_status:
        current_status = chat_status.get("status", "not found")
        await message.reply(f"Chatbot status: **{current_status}**")
    else:
        await message.reply("No status found for this chat.")

@yashika.on_message(filters.command(["repo", "source"]))
async def repo_cmd(_, m: Message):
    await m.reply_text("**Yashika Source**\nhttps://github.com/Kartiknishad36/Yashika_chat-1")
