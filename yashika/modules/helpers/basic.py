from pyrogram.types import Message

async def edit_or_reply(message: Message, *args, **kwargs):
    try:
        msg = await message.edit_text(*args, **kwargs)
    except Exception:
        msg = await message.reply(*args, **kwargs)
    return msg

async def reply_or_edit(message: Message, text: str):
    try:
        return await message.edit_text(text)
    except Exception:
        return await message.reply_text(text)
