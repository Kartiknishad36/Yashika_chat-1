import random
import time
from pyrogram import filters
from pyrogram.enums import ChatType
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from config import OWNER_ID
from yashika import _boot_, get_readable_time, yashika
from yashika.database.chats import add_served_chat, get_served_chats
from yashika.database.users import add_served_user, get_served_users

EMOJIS = ["🌸", "💕", "✨", "💖", "🦋"]
START_IMG = "https://files.catbox.moe/6px3gg.jpg"

@yashika.on_message(filters.command(["start", "aistart"]))
async def start_cmd(_, m: Message):
    users = len(await get_served_users())
    chats = len(await get_served_chats())
    up = get_readable_time(int(time.time() - _boot_))
    mention = m.from_user.mention if m.from_user else "User"
    if m.chat.type == ChatType.PRIVATE:
        await m.reply_text(random.choice(EMOJIS))
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("➕ Add to Group", url=f"https://t.me/{yashika.username}?startgroup=true")],
            [InlineKeyboardButton("📢 Channel", url="https://t.me/Murda_1")],
        ])
        await m.reply_photo(
            START_IMG,
            caption=(
                f"**🌸 Hey {mention}**\n\nI'm **Yashika** chatbot.\n"
                f"Users: `{users}` | Chats: `{chats}`\nUptime: `{up}`\n\n"
                f"/help · /ping · /chatbot"
            ),
            reply_markup=kb,
        )
        await add_served_user(m.from_user.id)
        try:
            if OWNER_ID:
                await yashika.send_message(int(OWNER_ID), f"👤 {mention} started (`{m.from_user.id}`)")
        except Exception:
            pass
    else:
        await m.reply_text(f"**Hey {mention}** 🌸\nYashika online. `/chatbot`")
        await add_served_chat(m.chat.id)

@yashika.on_message(filters.new_chat_members)
async def welcome(_, m: Message):
    for member in m.new_chat_members:
        if member.id == yashika.id:
            await add_served_chat(m.chat.id)
            await m.reply_text("**Thanks for adding Yashika!**\n`/lang` · `/chatbot`")

@yashika.on_message(filters.command(["help", "menu"]))
async def help_cmd(_, m: Message):
    await m.reply_text(
        "**📖 Yashika Help**\n\n"
        "/start /ping /chatbot /lang /status\n"
        "/chatgpt /gemini /bard\n"
        "/ban /mute /warn /tagall /zombies\n"
        "/couple /joke /afk /id /stats\n"
        "/clone /broadcast (owner)"
    )

@yashika.on_message(filters.command(["ping", "alive"]))
async def ping_cmd(_, m: Message):
    import psutil
    from datetime import datetime
    start = datetime.now()
    msg = await m.reply_text("⚡...")
    ms = (datetime.now() - start).microseconds / 1000
    up = get_readable_time(int(time.time() - _boot_))
    await msg.edit_text(
        f"**Pong** `{ms:.0f}`ms\nCPU `{psutil.cpu_percent()}%` RAM `{psutil.virtual_memory().percent}%`\nUp `{up}`"
    )
