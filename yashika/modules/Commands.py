"""Status / chatbot / language commands — Yashika."""
from pyrogram import Client, filters
from pyrogram.types import Message

from yashika import LOGGER, db, yashika

try:
    from yashika.modules.helpers.language import languages
except Exception:
    languages = {
        "english": "en",
        "hindi": "hi",
        "arabic": "ar",
        "russian": "ru",
        "spanish": "es",
        "french": "fr",
        "german": "de",
        "indonesian": "id",
        "portuguese": "pt",
        "bengali": "bn",
        "tamil": "ta",
        "telugu": "te",
        "marathi": "mr",
        "gujarati": "gu",
        "urdu": "ur",
    }

if db is not None:
    try:
        lang_db = db.ChatLangDb.LangCollection
    except Exception:
        try:
            lang_db = db.chat_lang
        except Exception:
            lang_db = None
    try:
        status_db = db.chatbot_status_db.status
    except Exception:
        try:
            status_db = db.ChatBotStatusDb.StatusCollection
        except Exception:
            try:
                status_db = db.chatbot_status
            except Exception:
                status_db = None
else:
    lang_db = None
    status_db = None


@yashika.on_message(filters.command("status"))
async def status_command(client: Client, message: Message):
    chat_id = message.chat.id
    if status_db is None:
        return await message.reply("MongoDB not connected — status unavailable.")
    try:
        chat_status = await status_db.find_one({"chat_id": chat_id})
        if chat_status:
            current_status = chat_status.get("status", "not found")
            await message.reply(f"Chatbot status for this chat: **{current_status}**")
        else:
            await message.reply("No status found for this chat.\nDefault: **enabled**")
    except Exception as e:
        LOGGER.error(f"status_command: {e}")
        await message.reply(f"Error: `{e}`")


@yashika.on_message(filters.command(["resetlang", "nolang"]))
async def reset_language(client: Client, message: Message):
    chat_id = message.chat.id
    if lang_db is None:
        return await message.reply_text("MongoDB not connected.")
    try:
        await lang_db.update_one(
            {"chat_id": chat_id}, {"$set": {"language": "nolang"}}, upsert=True
        )
        await message.reply_text(
            "**Bot language has been reset in this chat to mix language.**"
        )
    except Exception as e:
        await message.reply_text(f"Error: `{e}`")


@yashika.on_message(filters.command("chatbot"))
async def chatbot_command(client: Client, message: Message):
    command = (message.text or "").split()
    chat_id = message.chat.id

    if len(command) > 1:
        flag = command[1].lower()
        if status_db is None:
            return await message.reply_text(
                "MongoDB not set — chatbot always ON with fallback."
            )
        if flag in ["on", "enable"]:
            await status_db.update_one(
                {"chat_id": chat_id}, {"$set": {"status": "enabled"}}, upsert=True
            )
            await message.reply_text(
                "ᴄʜᴀᴛʙᴏᴛ ʜᴀꜱ ʙᴇᴇɴ **enabled** for this chat ✅."
            )
        elif flag in ["off", "disable"]:
            await status_db.update_one(
                {"chat_id": chat_id}, {"$set": {"status": "disabled"}}, upsert=True
            )
            await message.reply_text(
                "ᴄʜᴀᴛʙᴏᴛ ʜᴀꜱ ʙᴇᴇɴ **disabled** ꜰᴏʀ ᴛʜɪꜱ ᴄʜᴀᴛ ❌."
            )
        else:
            await message.reply_text(
                "ɪɴᴠᴀʟɪᴅ ᴏᴘᴛɪᴏɴ! ᴜꜱᴇ `/chatbot on` or `/chatbot off`."
            )
    else:
        # show current status if possible
        cur = "unknown"
        if status_db is not None:
            try:
                doc = await status_db.find_one({"chat_id": chat_id})
                cur = (doc or {}).get("status", "enabled (default)")
            except Exception:
                cur = "enabled (default)"
        await message.reply_text(
            "ᴘʟᴇᴀꜱᴇ ꜱᴘᴇᴄɪꜰʏ ᴀɴ ᴏᴘᴛɪᴏɴ ᴛᴏ ᴇɴᴀʙʟᴇ ᴏʀ ᴅɪꜱᴀʙʟᴇ ᴛʜᴇ ᴄʜᴀᴛʙᴏᴛ.\n\n"
            "ᴇxᴀᴍᴘʟᴇ: `/chatbot on` or `/chatbot off`\n\n"
            f"Current: **{cur}**"
        )


@yashika.on_message(filters.command(["lang", "language", "setlang"]))
async def set_language(client: Client, message: Message):
    command = (message.text or "").split()
    if len(command) > 1:
        lang_code = command[1].lower()
        # map full name -> code if present
        lang_code = languages.get(lang_code, lang_code)
        chat_id = message.chat.id
        if lang_db is None:
            return await message.reply_text("MongoDB not connected.")
        try:
            await lang_db.update_one(
                {"chat_id": chat_id},
                {"$set": {"language": lang_code}},
                upsert=True,
            )
            await message.reply_text(f"Language has been set to `{lang_code}`.")
        except Exception as e:
            await message.reply_text(f"Error: `{e}`")
    else:
        # short list for readability
        sample = ", ".join(f"`{k}`→`{v}`" for k, v in list(languages.items())[:15])
        await message.reply_text(
            "Please provide a language code after the command.\n"
            "**Example:** `/lang en` or `/lang hindi`\n\n"
            f"**Some codes:** {sample}\n..."
        )
