from pyrogram import filters
from pyrogram.types import CallbackQuery
from yashika import yashika

@yashika.on_callback_query(filters.regex("^noop$"))
async def noop_cb(_, q: CallbackQuery):
    await q.answer()
