import asyncio
from pyrogram import filters
from yashika import yashika

@yashika.on_edited_message(filters.group & ~filters.me)
async def delete_edited_message(client, message):
    await asyncio.sleep(2)
    try:
        await message.delete()
        await message.reply(
            f"**ʜᴇʏ, {message.from_user.mention}**\n"
            "ʏᴏᴜ ᴇᴅɪᴛᴇᴅ ᴍᴇssᴀɢᴇ — ᴅᴇʟᴇᴛᴇᴅ."
        )
    except Exception:
        pass
