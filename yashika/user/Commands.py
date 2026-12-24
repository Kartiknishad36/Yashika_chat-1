"""Userbot plugin — status / chatbot / lang (STRING_SESSION clients)."""
from pyrogram import Client, filters
from pyrogram.types import Message

from yashika import LOGGER, db

try:
    from yashika.user.helpers.language import languages
except Exception:
    try:
        from yashika.modules.helpers.language import languages
    except Exception:
        languages = {"english": "en", "hindi": "hi"}

if db is not None:
    try:
        lang_db = db.ChatLangDb.LangCollection
    except Exception:
        lang_db = None
    try:
        status_db = db.chatbot_status_db.status
    except Exception:
        try:
            status_db = db.chatbot_status
        except Exception:
            status_db = None
else:
    lang_db = None
    status_db = None


@Client.on_message(filters.command("status"))
async def status_command(client: Client, message: Message):
    chat_id = message.chat.id
    if status_db is None:
        return await message.reply("MongoDB not connected.")
    chat_status = await status_db.find_one({"chat_id": chat_id})
    if chat_status:
        await message.reply(
            f"Chatbot status: **{chat_status.get('status', 'not found')}**"
        )
    else:
        await message.reply("No status found (default enabled).")


@Client.on_message(filters.command(["resetlang", "nolang"]))
async def reset_language(client: Client, message: Message):
    if lang_db is None:
        return await message.reply_text("MongoDB not connected.")
    await lang_db.update_one(
        {"chat_id": message.chat.id}, {"$set": {"language": "nolang"}}, upsert=True
    )
    await message.reply_text("**Language reset to mix (nolang).**")


@Client.on_message(filters.command("chatbot"))
async def chatbot_command(client: Client, message: Message):
    command = (message.text or "").split()
    chat_id = message.chat.id
    if status_db is None:
        return await message.reply_text("MongoDB not set.")
    if len(command) > 1:
        flag = command[1].lower()
        if flag in ["on", "enable"]:
            await status_db.update_one(
                {"chat_id": chat_id}, {"$set": {"status": "enabled"}}, upsert=True
            )
            await message.reply_text("Chatbot **enabled** ✅")
        elif flag in ["off", "disable"]:
            await status_db.update_one(
                {"chat_id": chat_id}, {"$set": {"status": "disabled"}}, upsert=True
            )
            await message.reply_text("Chatbot **disabled** ❌")
        else:
            await message.reply_text("Use `/chatbot on` or `/chatbot off`.")
    else:
        await message.reply_text("Example: `/chatbot on` or `/chatbot off`")


@Client.on_message(filters.command(["lang", "language", "setlang"]))
async def set_language(client: Client, message: Message):
    command = (message.text or "").split()
    if len(command) > 1:
        lang_code = languages.get(command[1].lower(), command[1].lower())
        if lang_db is None:
            return await message.reply_text("MongoDB not connected.")
        await lang_db.update_one(
            {"chat_id": message.chat.id},
            {"$set": {"language": lang_code}},
            upsert=True,
        )
        await message.reply_text(f"Language set to `{lang_code}`.")
    else:
        await message.reply_text("Example: `/lang en` or `/lang hindi`")
