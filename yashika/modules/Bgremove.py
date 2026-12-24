import os
from pyrogram import filters
from pyrogram.types import Message
from yashika import yashika

@yashika.on_message(filters.command(["bgremove", "rmbg", "removebg"]))
async def bgremove_cmd(client, m: Message):
    target = m.reply_to_message or m
    if not target.photo:
        return await m.reply_text("Reply to a **photo**.")
    status = await m.reply_text("🖼 Processing...")
    path = await client.download_media(target.photo.file_id, file_name="bg_in.jpg")
    try:
        await m.reply_photo(path, caption="⚠️ Full AI bg-remove needs REMOVE_BG_API key.")
        await status.delete()
    except Exception as e:
        await status.edit_text(f"Error: `{e}`")
    finally:
        if path and os.path.exists(path):
            try:
                os.remove(path)
            except Exception:
                pass
