import traceback
from pyrogram import filters
from pyrogram.types import Message
from config import OWNER_ID
from yashika import yashika

@yashika.on_message(filters.command(["eval", "exec", "run"]) & filters.user(OWNER_ID))
async def eval_cmd(client, m: Message):
    if len(m.command) < 2 and not m.reply_to_message:
        return await m.reply_text("Usage: `/eval code`")
    code = m.text.split(None, 1)[1] if len(m.command) > 1 else m.reply_to_message.text
    try:
        result = eval(code)
        if hasattr(result, "__await__"):
            result = await result
        await m.reply_text(f"**Result:**\n`{result}`")
    except Exception:
        await m.reply_text(f"**Error:**\n`{traceback.format_exc()[-1500:]}`")
