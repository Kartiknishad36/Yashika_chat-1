from pyrogram import filters
from pyrogram.enums import ChatType
from pyrogram.types import InlineKeyboardMarkup, Message, CallbackQuery

from yashika import yashika
from yashika.helpers.buttons import HELP_BTNS
from yashika.helpers.texts import HELP_TXT, CHAT_HELP


@yashika.on_message(filters.command(["help", "menu"]))
async def help_cmd(_, m: Message):
    if m.chat.type != ChatType.PRIVATE:
        await m.reply_text("**Help ke liye mujhe DM karo** → /start")
        return
    await m.reply_text(HELP_TXT, reply_markup=InlineKeyboardMarkup(HELP_BTNS))


@yashika.on_callback_query(filters.regex(r"^help_"))
async def help_cb(_, q: CallbackQuery):
    data = q.data
    if data == "help_main":
        await q.message.edit_text(HELP_TXT, reply_markup=InlineKeyboardMarkup(HELP_BTNS))
    elif data == "help_chat":
        await q.message.edit_text(CHAT_HELP, reply_markup=InlineKeyboardMarkup(HELP_BTNS))
    elif data == "help_tools":
        await q.message.edit_text(
            "**🛠 Tools**\n/ping /id /stats /info",
            reply_markup=InlineKeyboardMarkup(HELP_BTNS),
        )
    elif data == "help_admin":
        await q.message.edit_text(
            "**👮 Admin**\n/ban /unban /mute /unmute /purge /pin",
            reply_markup=InlineKeyboardMarkup(HELP_BTNS),
        )
    elif data == "help_fun":
        await q.message.edit_text(
            "**🎮 Fun**\n/couple /quote /joke /ship",
            reply_markup=InlineKeyboardMarkup(HELP_BTNS),
        )
    await q.answer()


@yashika.on_callback_query(filters.regex("^close$"))
async def close_cb(_, q: CallbackQuery):
    try:
        await q.message.delete()
    except Exception:
        await q.answer("Closed")
