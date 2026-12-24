from pyrogram import filters
from pyrogram.enums import ChatAction
from pyrogram.types import Message
from yashika import yashika

try:
    from yashika_api import api
except Exception:
    class _F:
        async def bard(self, t): return f"📝 {t[:300]}"
    api = _F()

@yashika.on_message(filters.command(["bard"], prefixes=["+", ".", "/", "?", "$", "#", "!"]))
async def bard_hnda(client, message: Message):
    if len(message.command) < 2 and not message.reply_to_message:
        await message.reply_text("Example:\n\n`/bard write a poem`")
        return
    if message.reply_to_message and message.reply_to_message.text:
        user_text = message.reply_to_message.text
    else:
        user_text = " ".join(message.command[1:])
    await client.send_chat_action(message.chat.id, ChatAction.TYPING)
    try:
        results = await api.bard(user_text)
        await message.reply_text(results)
    except Exception as e:
        await message.reply_text(f"error: {e}")
