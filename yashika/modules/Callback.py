from pyrogram import filters
from pyrogram.types import CallbackQuery
from yashika import db, yashika

status_db = db.chatbot_status if db is not None else None

@yashika.on_callback_query(filters.regex(r"^(enable|disable)_chatbot$"))
async def chatbot_cb(_, q: CallbackQuery):
    chat_id = q.message.chat.id
    if status_db is not None:
        st = "enabled" if q.data.startswith("enable") else "disabled"
        await status_db.update_one({"chat_id": chat_id}, {"$set": {"status": st}}, upsert=True)
    if q.data.startswith("enable"):
        await q.answer("Chatbot ON ✅", show_alert=True)
        await q.message.edit_text("**Chatbot enabled** ✅")
    else:
        await q.answer("Chatbot OFF", show_alert=True)
        await q.message.edit_text("**Chatbot disabled** ❌")

@yashika.on_callback_query(filters.regex("^close$"))
async def close_cb(_, q: CallbackQuery):
    try:
        await q.message.delete()
    except Exception:
        await q.answer("Closed")
