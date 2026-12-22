"""Auto chat reply — learns + fallback. Pure Pyrogram."""
import random
from datetime import datetime, timedelta

from pyrogram import filters
from pyrogram.types import InlineKeyboardMarkup, Message, CallbackQuery

from yashika import LOGGER, db, yashika
from yashika.database.chats import add_served_chat
from yashika.database.users import add_served_user
from yashika.helpers.buttons import CHATBOT_ON

status_col = db.chatbot_status if db is not None else None
words_col = db.chat_words if db is not None else None

replies_cache = []
blocklist = {}
message_counts = {}

FALLBACK = [
    "Haan bolo? 😊",
    "Main sun rahi hu...",
    "Kya haal hai?",
    "Hmm, samajh gayi. Aur batao?",
    "Bolo na 💬",
    "Ji?",
    "Haan haan, suno...",
    "Acha, phir?",
    "Interesting 🌸",
    "Sachi? Aur batao!",
]


async def load_replies_cache():
    global replies_cache
    if words_col is None:
        replies_cache = []
        LOGGER.info("Chatbot: no DB — fallback replies only")
        return
    try:
        replies_cache = await words_col.find().to_list(length=5000)
        LOGGER.info(f"Chatbot cache: {len(replies_cache)} replies")
    except Exception as e:
        LOGGER.error(f"cache load: {e}")
        replies_cache = []


async def get_status(chat_id: int) -> str:
    if status_col is None:
        return "enabled"
    try:
        doc = await status_col.find_one({"chat_id": chat_id})
        return (doc or {}).get("status", "enabled")
    except Exception:
        return "enabled"


async def set_status(chat_id: int, status: str):
    if status_col is None:
        return
    await status_col.update_one(
        {"chat_id": chat_id}, {"$set": {"status": status}}, upsert=True
    )


async def get_reply(word: str):
    if not replies_cache:
        return None
    matched = [r for r in replies_cache if r.get("word") == word]
    pool = matched or replies_cache
    return random.choice(pool) if pool else None


async def save_pair(word: str, text: str, check: str = "none"):
    global replies_cache
    if not word or not text or words_col is None:
        return
    data = {"word": word, "text": text, "check": check}
    try:
        await words_col.insert_one(data)
        replies_cache.append(data)
    except Exception:
        pass


@yashika.on_message(filters.command("chatbot"))
async def chatbot_toggle(_, m: Message):
    title = m.chat.title or "Private"
    await m.reply_text(
        f"**Chat:** {title}\nEnable/Disable Yashika auto-reply:",
        reply_markup=InlineKeyboardMarkup(CHATBOT_ON),
    )


@yashika.on_message(filters.command("status"))
async def status_cmd(_, m: Message):
    st = await get_status(m.chat.id)
    await m.reply_text(f"**Chatbot status:** `{st}`")


@yashika.on_callback_query(filters.regex(r"^(enable|disable)_chatbot$"))
async def chatbot_cb(_, q: CallbackQuery):
    chat_id = q.message.chat.id
    if q.data.startswith("enable"):
        await set_status(chat_id, "enabled")
        await q.answer("Chatbot ON ✅", show_alert=True)
        await q.message.edit_text("**Chatbot enabled** ✅")
    else:
        await set_status(chat_id, "disabled")
        await q.answer("Chatbot OFF", show_alert=True)
        await q.message.edit_text("**Chatbot disabled** ❌")


@yashika.on_message(
    filters.incoming & ~filters.bot & ~filters.via_bot & ~filters.service,
    group=50,
)
async def auto_chat(_, m: Message):
    global blocklist, message_counts
    try:
        if not m.from_user:
            return
        text = (m.text or m.caption or "").strip()
        if not text:
            return
        if text[0] in "!/?.@#":
            try:
                if m.chat.type.name in ("GROUP", "SUPERGROUP"):
                    await add_served_chat(m.chat.id)
                else:
                    await add_served_user(m.from_user.id)
            except Exception:
                pass
            return

        uid = m.from_user.id
        now = datetime.now()
        blocklist = {k: v for k, v in blocklist.items() if v > now}
        if uid in blocklist:
            return

        entry = message_counts.get(uid)
        if not entry or (now - entry["last"]).total_seconds() > 3:
            message_counts[uid] = {"count": 1, "last": now}
        else:
            entry["count"] += 1
            entry["last"] = now
            if entry["count"] >= 8:
                blocklist[uid] = now + timedelta(minutes=1)
                message_counts.pop(uid, None)
                await m.reply_text(f"**{m.from_user.mention}** spam — 1 min slow down.")
                return

        if await get_status(m.chat.id) == "disabled":
            return

        should = False
        if m.reply_to_message and m.reply_to_message.from_user:
            if m.reply_to_message.from_user.id == yashika.id:
                should = True
            else:
                try:
                    src = m.reply_to_message.text or m.reply_to_message.caption
                    if src and m.text:
                        await save_pair(src, m.text)
                except Exception:
                    pass
                return
        else:
            should = True

        if not should:
            return

        data = await get_reply(text)
        if data and data.get("text"):
            body = data["text"]
            check = data.get("check") or "none"
            try:
                if check == "sticker":
                    await m.reply_sticker(body)
                elif check == "photo":
                    await m.reply_photo(body)
                else:
                    await m.reply_text(body)
            except Exception:
                await m.reply_text(random.choice(FALLBACK))
        else:
            await m.reply_text(random.choice(FALLBACK))

        if m.reply_to_message and m.reply_to_message.from_user and m.reply_to_message.from_user.id == yashika.id:
            src = m.reply_to_message.text or ""
            if src and m.text:
                await save_pair(src, m.text)

    except Exception as e:
        LOGGER.error(f"auto_chat: {type(e).__name__}: {e}")
