import random
from datetime import datetime, timedelta

from deep_translator import GoogleTranslator
from pyrogram import Client, filters
from pyrogram.errors import MessageEmpty
from pyrogram.types import Message

from yashika import LOGGER, db, yashika
from yashika.database.chats import add_served_chat
from yashika.database.users import add_served_user

try:
    from yashika.plugin.helpers import chatai
except Exception:
    try:
        from yashika.modules.helpers import chatai
    except Exception:
        chatai = None

if db is not None:
    try:
        lang_db = db.ChatLangDb.LangCollection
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

replies_cache = []
blocklist = {}
message_counts = {}

FALLBACK_REPLIES = [
    "Haan bolo? 😊",
    "Main sun raha hu...",
    "Kya haal hai?",
    "Hmm, samajh gaya. Aur batao?",
    "Bolo na 💬",
    "Ji?",
    "Haan haan, suno...",
    "Achha!",
    "Sahi kaha",
    "Aur?",
]


async def load_replies_cache():
    global replies_cache
    if chatai is None:
        replies_cache = []
        LOGGER.warning("chatai DB not available — using fallback replies")
        return
    try:
        replies_cache = await chatai.find().to_list(length=None)
        LOGGER.info(f"Chatbot cache loaded: {len(replies_cache or [])} replies")
    except Exception as e:
        LOGGER.error(f"load_replies_cache: {e}")
        replies_cache = []


async def save_reply(original_message: Message, reply_message: Message):
    global replies_cache
    if chatai is None or not original_message or not original_message.text:
        return
    try:
        reply_data = {"word": original_message.text, "text": None, "check": "none"}
        if reply_message.sticker:
            reply_data["text"] = reply_message.sticker.file_id
            reply_data["check"] = "sticker"
        elif reply_message.photo:
            reply_data["text"] = reply_message.photo.file_id
            reply_data["check"] = "photo"
        elif reply_message.video:
            reply_data["text"] = reply_message.video.file_id
            reply_data["check"] = "video"
        elif reply_message.audio:
            reply_data["text"] = reply_message.audio.file_id
            reply_data["check"] = "audio"
        elif reply_message.animation:
            reply_data["text"] = reply_message.animation.file_id
            reply_data["check"] = "gif"
        elif reply_message.voice:
            reply_data["text"] = reply_message.voice.file_id
            reply_data["check"] = "voice"
        elif reply_message.text:
            reply_data["text"] = reply_message.text
            reply_data["check"] = "none"
        else:
            return
        await chatai.insert_one(reply_data)
        replies_cache.append(reply_data)
    except Exception as e:
        LOGGER.error(f"save_reply: {e}")


async def get_reply(word: str):
    if not word:
        return None
    word_lower = word.lower()
    candidates = [r for r in (replies_cache or []) if r.get("word") and word_lower in r["word"].lower()]
    if not candidates and replies_cache:
        candidates = replies_cache
    if candidates:
        return random.choice(candidates)
    return None


async def get_chat_language(chat_id):
    if lang_db is None:
        return "en"
    try:
        doc = await lang_db.find_one({"chat_id": chat_id})
        return (doc or {}).get("language", "en")
    except Exception:
        return "en"


async def is_chatbot_enabled(chat_id) -> bool:
    if status_db is None:
        return True
    try:
        doc = await status_db.find_one({"chat_id": chat_id})
        if not doc:
            return True
        return doc.get("status", "enabled") == "enabled"
    except Exception:
        return True


@yashika.on_message(filters.command(["chatbot", "chat"]))
async def chatbot_toggle(client: Client, message: Message):
    chat_id = message.chat.id
    if status_db is None:
        return await message.reply_text("MongoDB not connected — chatbot always ON with fallback.")
    args = message.text.split(None, 1)
    if len(args) < 2:
        on = await is_chatbot_enabled(chat_id)
        return await message.reply_text(
            f"Chatbot is **{'ON ✅' if on else 'OFF ❌'}**\nUse `/chatbot on` or `/chatbot off`"
        )
    arg = args[1].lower().strip()
    if arg in ("on", "enable", "yes", "true"):
        await status_db.update_one({"chat_id": chat_id}, {"$set": {"status": "enabled"}}, upsert=True)
        await message.reply_text("**Chatbot enabled** ✅")
    elif arg in ("off", "disable", "no", "false"):
        await status_db.update_one({"chat_id": chat_id}, {"$set": {"status": "disabled"}}, upsert=True)
        await message.reply_text("**Chatbot disabled** ❌")
    else:
        await message.reply_text("Usage: `/chatbot on` | `/chatbot off`")


@yashika.on_message(filters.command(["lang", "language"]))
async def set_lang_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        cur = await get_chat_language(message.chat.id)
        return await message.reply_text(f"Current language: `{cur}`\nUsage: `/lang hi` or `/lang en`")
    code = message.command[1].lower()
    if lang_db is not None:
        await lang_db.update_one(
            {"chat_id": message.chat.id}, {"$set": {"language": code}}, upsert=True
        )
    await message.reply_text(f"Language set to `{code}`")


@yashika.on_message(
    filters.incoming
    & ~filters.bot
    & ~filters.via_bot
    & ~filters.service
    & ~filters.command(["start", "help", "ping", "chatbot", "lang", "status", "id"]),
    group=50,
)
async def chatbot_response(client: Client, message: Message):
    global blocklist, message_counts
    try:
        if not message.from_user:
            return
        chat_id = message.chat.id
        user_id = message.from_user.id
        current_time = datetime.now()
        text = (message.text or message.caption or "").strip()

        if text and text[0] in "!/?.@#":
            try:
                if message.chat.type.name in ("GROUP", "SUPERGROUP"):
                    await add_served_chat(chat_id)
                else:
                    await add_served_user(user_id)
            except Exception:
                pass
            return

        if not text:
            return

        if not await is_chatbot_enabled(chat_id):
            return

        # only reply on private OR reply-to-bot OR mention in groups (soft)
        is_private = message.chat.type.name == "PRIVATE"
        is_reply_to_me = (
            message.reply_to_message
            and message.reply_to_message.from_user
            and message.reply_to_message.from_user.id == yashika.id
        )
        is_mention = bool(message.entities) and any(
            getattr(e, "type", None) and "mention" in str(e.type).lower() for e in (message.entities or [])
        )
        if not (is_private or is_reply_to_me or is_mention):
            # still learn from replies between users
            if message.reply_to_message and message.reply_to_message.from_user:
                try:
                    await save_reply(message.reply_to_message, message)
                except Exception:
                    pass
            return

        blocklist = {uid: t for uid, t in blocklist.items() if t > current_time}
        if user_id in blocklist:
            return

        if user_id not in message_counts:
            message_counts[user_id] = {"count": 1, "last_time": current_time}
        else:
            diff = (current_time - message_counts[user_id]["last_time"]).total_seconds()
            if diff <= 3:
                message_counts[user_id]["count"] += 1
            else:
                message_counts[user_id] = {"count": 1, "last_time": current_time}
            if message_counts[user_id]["count"] >= 5:
                blocklist[user_id] = current_time + timedelta(minutes=1)
                message_counts.pop(user_id, None)
                return await message.reply_text("Too fast — wait 1 min.")
            message_counts[user_id]["last_time"] = current_time

        try:
            if is_private:
                await add_served_user(user_id)
            else:
                await add_served_chat(chat_id)
        except Exception:
            pass

        reply = await get_reply(text)
        if reply and reply.get("text"):
            body = reply["text"]
            check = reply.get("check", "none")
            try:
                if check == "sticker":
                    await message.reply_sticker(body)
                elif check == "photo":
                    await message.reply_photo(body)
                elif check == "video":
                    await message.reply_video(body)
                elif check == "audio":
                    await message.reply_audio(body)
                elif check == "gif":
                    await message.reply_animation(body)
                elif check == "voice":
                    await message.reply_voice(body)
                else:
                    chat_lang = await get_chat_language(chat_id)
                    out = body
                    if chat_lang and chat_lang not in ("nolang", "en") and body:
                        try:
                            out = GoogleTranslator(source="auto", target=chat_lang).translate(body) or body
                        except Exception:
                            out = body
                    await message.reply_text(out)
            except Exception as e:
                LOGGER.error(f"reply send: {e}")
                await message.reply_text(random.choice(FALLBACK_REPLIES))
        else:
            await message.reply_text(random.choice(FALLBACK_REPLIES))

        if message.reply_to_message and message.reply_to_message.from_user:
            try:
                await save_reply(message.reply_to_message, message)
            except Exception:
                pass

    except MessageEmpty:
        try:
            await message.reply_text("🙄")
        except Exception:
            pass
    except Exception as e:
        LOGGER.error(f"chatbot_response: {type(e).__name__}: {e}")
