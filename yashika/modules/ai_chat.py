"""AI chat commands — ChatGPT / Gemini / Bard style."""
from pyrogram import filters
from pyrogram.enums import ChatAction
from pyrogram.types import Message

from yashika import yashika

try:
    from BadAPI import api
except Exception:
    class _Fake:
        async def chatgpt(self, t): return f"🤖 (demo) You asked: {t[:200]}"
        async def gemini(self, t): return f"✨ (demo) Gemini: {t[:200]}"
        async def bard(self, t): return f"📝 (demo) Bard: {t[:200]}"
    api = _Fake()


def _q(m: Message) -> str:
    if m.reply_to_message and (m.reply_to_message.text or m.reply_to_message.caption):
        return m.reply_to_message.text or m.reply_to_message.caption
    if len(m.command) > 1:
        return m.text.split(None, 1)[1]
    return ""


@yashika.on_message(filters.command(["chatgpt", "ai", "ask"]))
async def chatgpt_cmd(client, m: Message):
    q = _q(m)
    if not q:
        return await m.reply_text("Example:\n`/chatgpt where is tajmahal?`")
    await client.send_chat_action(m.chat.id, ChatAction.TYPING)
    try:
        await m.reply_text(await api.chatgpt(q))
    except Exception as e:
        await m.reply_text(f"Error: `{e}`")


@yashika.on_message(filters.command(["gemini", "gpt"]))
async def gemini_cmd(client, m: Message):
    q = _q(m)
    if not q:
        return await m.reply_text("Example:\n`/gemini explain gravity`")
    await client.send_chat_action(m.chat.id, ChatAction.TYPING)
    try:
        await m.reply_text(await api.gemini(q))
    except Exception as e:
        await m.reply_text(f"Error: `{e}`")


@yashika.on_message(filters.command(["bard"]))
async def bard_cmd(client, m: Message):
    q = _q(m)
    if not q:
        return await m.reply_text("Example:\n`/bard write a poem`")
    await client.send_chat_action(m.chat.id, ChatAction.TYPING)
    try:
        await m.reply_text(await api.bard(q))
    except Exception as e:
        await m.reply_text(f"Error: `{e}`")
