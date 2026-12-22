"""Start / welcome handlers — pure Pyrogram."""
import random
import time

from pyrogram import filters
from pyrogram.enums import ChatType
from pyrogram.types import InlineKeyboardMarkup, Message

from config import OWNER_ID
from yashika import LOGGER, _boot_, get_readable_time, yashika
from yashika.database.chats import add_served_chat, get_served_chats
from yashika.database.users import add_served_user, get_served_users
from yashika.helpers.buttons import start_buttons
from yashika.helpers.texts import START_TXT

EMOJIS = ["🌸", "💕", "✨", "💖", "🦋"]


@yashika.on_message(filters.command(["start", "aistart"]))
async def start_cmd(_, m: Message):
    users = len(await get_served_users())
    chats = len(await get_served_chats())
    up = get_readable_time(int(time.time() - _boot_))
    mention = m.from_user.mention if m.from_user else "User"

    if m.chat.type == ChatType.PRIVATE:
        await m.reply_text(random.choice(EMOJIS))
        text = START_TXT.format(mention=mention, users=users, chats=chats, uptime=up)
        await m.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(start_buttons(yashika.username)),
            disable_web_page_preview=True,
        )
        await add_served_user(m.from_user.id)
        try:
            if OWNER_ID:
                await yashika.send_message(
                    int(OWNER_ID),
                    f"👤 {mention} started bot\nID: `{m.from_user.id}`",
                )
        except Exception:
            pass
    else:
        await m.reply_text(
            f"**Hey {mention}** 🌸\nYashika is online in this group!\nAuto-reply: `/chatbot`",
        )
        await add_served_chat(m.chat.id)


@yashika.on_message(filters.new_chat_members)
async def on_added(_, m: Message):
    for member in m.new_chat_members:
        if member.id == yashika.id:
            await add_served_chat(m.chat.id)
            await m.reply_text(
                "**Thanks for adding Yashika!** 🌸\n"
                "Set language: `/lang`\n"
                "Enable chat: `/chatbot`"
            )
            try:
                if OWNER_ID:
                    await yashika.send_message(
                        int(OWNER_ID),
                        f"➕ Added to **{m.chat.title}** (`{m.chat.id}`)\n"
                        f"By: {m.from_user.mention if m.from_user else '?'}",
                    )
            except Exception:
                pass
