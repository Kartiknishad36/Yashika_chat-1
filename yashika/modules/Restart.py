import os
from pyrogram import filters, Client
from pyrogram.types import Message
from yashika import yashika
from config import OWNER_ID

@yashika.on_message(filters.command(["restart"]) & filters.user(int(OWNER_ID)))
async def restart(client: Client, message: Message):
    reply = await message.reply_text("**🔁 Rᴇsᴛᴀʀᴛɪɴɢ 🔥 ...**")
    await message.delete()
    await reply.edit_text(
        "🥀 SᴜᴄᴄᴇssFᴜʟʟʏ RᴇSᴛᴀʀᴛᴇᴅ ︎ᴄʜᴀᴛʙᴏᴛ  🔥 ...\n\n"
        "💕 Pʟᴇᴀsᴇ Wᴀɪᴛ 1-2 MɪN Fᴏʀ Lᴏᴀᴅ Usᴇʀ Pʟᴜɢɪɴs ✨ ..."
    )
    os.system(f"kill -9 {os.getpid()} && python3 -m yashika")
