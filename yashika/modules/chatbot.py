import random
from datetime import datetime, timedelta

from deep_translator import GoogleTranslator
from pyrogram import Client, filters
from pyrogram.enums import ChatType
from pyrogram.errors import MessageEmpty
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from yashika import LOGGER, db, yashika
from yashika.database.chats import add_served_chat
from yashika.database.users import add_served_user

try:
    from yashika.modules.helpers.storage import chatai
except Exception:
    try:
        from yashika.plugin.helpers.storage import chatai
    except Exception:
        chatai = None

try:
    from yashika.modules.helpers.language import languages
except Exception:
    languages = {"english": "en", "hindi": "hi"}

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

replies_cache = []
blocklist = {}
message_counts = {}

FALLBACK = [
    "Haan bolo? 😊",
    "Main sun rahi hu...",
    "Kya haal hai?",
    "Hmm, samajh gaya. Aur batao?",
    "Bolo na 💬",
    "Ji?",
    "Sahi kaha",
    "Aur?",
]

CHATBOT_KB = InlineKeyboardMarkup(
    [
        [
            InlineKeyboardButton("Enable ✅", callback_data="enable_chatbot"),
            InlineKeyboardButton("Disable ❌", callback_data="disable_chatbot"),
        ]
    ]
)


async def load_replies_cache():
    global replies_cache
    if chatai is None:
        replies_cache = []
        LOGGER.warning("chatai DB not available — fallback replies only")
        return
    try:
        replies_cache = await chatai.find().to_list(length=None)
        LOGGER.info(f"Chatbot cache: {len(replies_cache or [])} replies")
    except Exception as e:
        LOGGER.error(f"load_replies_cache: {e}")
        replies_cache = []


async def save_reply(original_message: Message, reply_message: Message):
    global replies_cache
    if chatai is None or not original_message or not original_message.text:
        return
    try:
        reply_data = {
            "word": original_message.text,
            "text": None,
            "check": "none",
        }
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

        is_chat = await chatai.find_one(reply_data)
        if not is_chat:
            await chatai.insert_one(reply_data)
            replies_cache.append(reply_data)
    except Exception as e:
        LOGGER.error(f"save_reply: {e}")


async def get_reply(word: str):
    global replies_cache
    if not word:
        return None
    if not replies_cache:
        await load_replies_cache()
    relevant = [r for r in replies_cache if r.get("word") == word]
    if not relevant:
        # soft match
        wl = word.lower()
        relevant = [
            r for r in replies_cache
            if r.get("word") and wl in str(r["word"]).lower()
        ]
    if not relevant:
        relevant = replies_cache
    return random.choice(relevant) if relevant else None


async def get_chat_language(chat_id):
    if lang_db is None:
        return None
    try:
        chat_lang = await lang_db.find_one({"chat_id": chat_id})
        if chat_lang and "language" in chat_lang:
            return chat_lang["language"]
    except Exception:
        pass
    return None


async def is_enabled(chat_id) -> bool:
    if status_db is None:
        return True
    try:
        doc = await status_db.find_one({"chat_id": chat_id})
        if not doc:
            return True
        return doc.get("status", "enabled") != "disabled"
    except Exception:
        return True


@yashika.on_message(filters.command(["chatbot", "chat"]))
async def chatbot_toggle(client: Client, message: Message):
    chat_id = message.chat.id
    if len(message.command) < 2:
        on = await is_enabled(chat_id)
        return await message.reply_text(
            f"**Chatbot:** {'ON ✅' if on else 'OFF ❌'}\n"
            f"Use: `/chatbot on` | `/chatbot off`",
            reply_markup=CHATBOT_KB,
        )
    arg = message.command[1].lower()
    if status_db is None:
        return await message.reply_text("MongoDB not set — chatbot always ON (fallback).")
    if arg in ("on", "enable", "yes", "true"):
        await status_db.update_one(
            {"chat_id": chat_id}, {"$set": {"status": "enabled"}}, upsert=True
        )
        await message.reply_text("**Chatbot enabled** ✅")
    elif arg in ("off", "disable", "no", "false"):
        await status_db.update_one(
            {"chat_id": chat_id}, {"$set": {"status": "disabled"}}, upsert=True
        )
        await message.reply_text("**Chatbot disabled** ❌")
    else:
        await message.reply_text("Usage: `/chatbot on` | `/chatbot off`", reply_markup=CHATBOT_KB)


@yashika.on_callback_query(filters.regex(r"^(enable|disable)_chatbot$"))
async def chatbot_cb(_, q: CallbackQuery):
    chat_id = q.message.chat.id
    if status_db is not None:
        st = "enabled" if q.data.startswith("enable") else "disabled"
        await status_db.update_one(
            {"chat_id": chat_id}, {"$set": {"status": st}}, upsert=True
        )
    if q.data.startswith("enable"):
        await q.answer("Chatbot ON ✅", show_alert=True)
        await q.message.edit_text("**Chatbot enabled** ✅")
    else:
        await q.answer("Chatbot OFF", show_alert=True)
        await q.message.edit_text("**Chatbot disabled** ❌")


@yashika.on_message(filters.command(["lang", "language"]))
async def set_lang_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        cur = await get_chat_language(message.chat.id) or "en"
        return await message.reply_text(
            f"Current language: `{cur}`\nUsage: `/lang hi` or `/lang en`"
        )
    code = message.command[1].lower()
    # allow full name from languages dict
    code = languages.get(code, code)
    if lang_db is not None:
        await lang_db.update_one(
            {"chat_id": message.chat.id},
            {"$set": {"language": code}},
            upsert=True,
        )
    await message.reply_text(f"Language set to `{code}`")


@yashika.on_message(
    filters.incoming
    & ~filters.bot
    & ~filters.via_bot
    & ~filters.service,
    group=50,
)
async def chatbot_response(client: Client, message: Message):
    global blocklist, message_counts
    try:
        if not message.from_user:
            return

        chat_id = message.chat.id
        user_id = message.from_user.id
        text = (message.text or message.caption or "").strip()

        # status check
        if not await is_enabled(chat_id):
            return

        # skip pure commands but track served
        if text and text[0] in "!/?.@#":
            try:
                if message.chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
                    await add_served_chat(chat_id)
                else:
                    await add_served_user(user_id)
            except Exception:
                pass
            return

        if not text:
            return

        # reply when: private OR reply-to-bot OR no reply (optional soft)
        is_private = message.chat.type == ChatType.PRIVATE
        is_reply_to_me = (
            message.reply_to_message
            and message.reply_to_message.from_user
            and message.reply_to_message.from_user.id == client.me.id
        )
        no_reply = not message.reply_to_message

        # learn from any reply chain
        if message.reply_to_message and message.reply_to_message.from_user:
            try:
                await save_reply(message.reply_to_message, message)
            except Exception:
                pass

        if not (is_private or is_reply_to_me or (is_private is False and is_reply_to_me)):
            # groups: only reply when mentioned/replied to bot
            if not is_reply_to_me and not is_private:
                return

        # rate limit
        now = datetime.now()
        blocklist = {u: t for u, t in blocklist.items() if t > now}
        if user_id in blocklist:
            return
        if user_id not in message_counts:
            message_counts[user_id] = {"count": 1, "last": now}
        else:
            diff = (now - message_counts[user_id]["last"]).total_seconds()
            if diff <= 3:
                message_counts[user_id]["count"] += 1
            else:
                message_counts[user_id] = {"count": 1, "last": now}
            if message_counts[user_id]["count"] >= 6:
                blocklist[user_id] = now + timedelta(minutes=1)
                message_counts.pop(user_id, None)
                return
            message_counts[user_id]["last"] = now

        try:
            if is_private:
                await add_served_user(user_id)
            else:
                await add_served_chat(chat_id)
        except Exception:
            pass

        reply_data = await get_reply(text)
        if reply_data and reply_data.get("text"):
            body = reply_data["text"]
            check = reply_data.get("check", "none")
            chat_lang = await get_chat_language(chat_id)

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
                    out = body
                    if chat_lang and chat_lang not in ("nolang", "en", None):
                        try:
                            out = (
                                GoogleTranslator(source="auto", target=chat_lang).translate(body)
                                or body
                            )
                        except Exception:
                            out = body
                    await message.reply_text(out)
            except Exception as e:
                LOGGER.error(f"reply send: {e}")
                await message.reply_text(random.choice(FALLBACK))
        else:
            await message.reply_text(random.choice(FALLBACK))

    except MessageEmpty:
        try:
            await message.reply_text("🙄🙄")
        except Exception:
            pass
    except Exception as e:
        LOGGER.error(f"chatbot_response: {type(e).__name__}: {e}")
