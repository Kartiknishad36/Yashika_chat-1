from pyrogram import filters
from pyrogram.enums import ChatAction
from pyrogram.types import Message
from yashika import yashika

try:
    from BadAPI import api
except Exception:
    class _F:
        async def chatgpt(self, t): return f"🤖 {t[:300]}"
        async def gemini(self, t): return f"✨ {t[:300]}"
        async def bard(self, t): return f"📝 {t[:300]}"
    api = _F()

@yashika.on_message(filters.command(["chatgpt", "ai", "ask"], prefixes=["+", ".", "/", "?", "$", "#", "!"]))
async def chatgpt_hnda(client, message: Message):
    if len(message.command) < 2 and not message.reply_to_message:
        await message.reply_text("Example:\n\n`/chatgpt where is tajmahal?`")
        return
    if message.reply_to_message and message.reply_to_message.text:
        user_text = message.reply_to_message.text
    else:
        user_text = " ".join(message.command[1:])
    await client.send_chat_action(message.chat.id, ChatAction.TYPING)
    try:
        results = await api.chatgpt(user_text)
        await message.reply_text(results)
    except Exception as e:
        await message.reply_text(f"error: {e}")
