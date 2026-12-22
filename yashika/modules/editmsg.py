from pyrogram import filters
from pyrogram.types import Message
from yashika import yashika

@yashika.on_message(filters.command(["edit", "ed"]))
async def edit_cmd(_, m: Message):
    if not m.reply_to_message:
        return await m.reply_text("Reply to bot message + `/edit new text`")
    if len(m.command) < 2:
        return await m.reply_text("Usage: reply `/edit new text`")
    new = m.text.split(None, 1)[1]
    try:
        await m.reply_to_message.edit_text(new)
        await m.delete()
    except Exception as e:
        await m.reply_text(f"Can't edit: `{e}`")
