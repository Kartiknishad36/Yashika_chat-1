from pyrogram import filters
from pyrogram.types import Message
from yashika import yashika

@yashika.on_message(filters.command(["telegraph", "tg", "paste"]))
async def telegraph_cmd(_, m: Message):
    text = None
    if m.reply_to_message and m.reply_to_message.text:
        text = m.reply_to_message.text
    elif len(m.command) > 1:
        text = m.text.split(None, 1)[1]
    if not text:
        return await m.reply_text("Reply to text or `/telegraph your text`")
    await m.reply_text(f"**📄 Paste**\n\n{text[:3500]}")
