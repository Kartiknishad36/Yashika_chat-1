from pyrogram import filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, CallbackQuery

from yashika import db, yashika

lang_col = db.chat_lang if db is not None else None

LANGS = {"English": "en", "Hindi": "hi", "Hinglish": "nolang"}


async def get_lang(chat_id):
    if lang_col is None:
        return "nolang"
    try:
        doc = await lang_col.find_one({"chat_id": chat_id})
        return (doc or {}).get("language", "nolang")
    except Exception:
        return "nolang"


@yashika.on_message(filters.command(["lang", "language", "setlang"]))
async def lang_cmd(_, m: Message):
    buttons = [
        [InlineKeyboardButton(name, callback_data=f"setlang_{code}")]
        for name, code in LANGS.items()
    ]
    buttons.append([InlineKeyboardButton("Close", callback_data="close")])
    cur = await get_lang(m.chat.id)
    await m.reply_text(
        f"**Current language:** `{cur}`\nSelect chat language:",
        reply_markup=InlineKeyboardMarkup(buttons),
    )


@yashika.on_callback_query(filters.regex(r"^setlang_"))
async def setlang_cb(_, q: CallbackQuery):
    code = q.data.split("_", 1)[1]
    if lang_col is not None:
        await lang_col.update_one(
            {"chat_id": q.message.chat.id},
            {"$set": {"language": code}},
            upsert=True,
        )
    await q.answer(f"Language set: {code}", show_alert=True)
    await q.message.edit_text(f"**Language set to** `{code}` ✅")
