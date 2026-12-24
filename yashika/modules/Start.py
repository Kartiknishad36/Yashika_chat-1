"""Main-bot Start / help / ping / stats / id — Yashika."""
import asyncio
import random
import time
from datetime import datetime

import psutil
from pyrogram import filters
from pyrogram.enums import ChatType, ParseMode
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

from config import OWNER_ID, OWNER_USERNAME
from yashika import LOGGER, _boot_, get_readable_time, yashika
from yashika.database.chats import add_served_chat, get_served_chats
from yashika.database.users import add_served_user, get_served_users

IMG = "https://files.catbox.moe/6px3gg.jpg"
EMOJIOS = ["💞", "❤️", "💕", "💘", "💗"]

START_TXT = (
    "**🌸 Hey {mention}!**\n\n"
    "I'm **Yashika** — AI chatbot.\n"
    "Users: `{users}` | Chats: `{chats}`\n"
    "Uptime: `{uptime}`"
)

HELP_TXT = (
    "**📖 Yashika Help**\n\n"
    "/start /help /ping /stats /id\n"
    "/chatbot on|off /lang /status\n"
    "/broadcast /gcast (owner)"
)

KB = InlineKeyboardMarkup(
    [
        [InlineKeyboardButton("📢 Channel", url="https://t.me/Murda_1")],
        [InlineKeyboardButton("Repo", url="https://github.com/Kartiknishad36/Yashika_chat-1")],
    ]
)


async def sys_stats():
    up = get_readable_time(int(time.time() - (_boot_ or time.time())))
    cpu = psutil.cpu_percent(interval=0.3)
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage("/").percent
    return up, f"{cpu}%", f"{ram}%", f"{disk}%"


@yashika.on_message(filters.command(["start", "aistart"]))
async def start_cmd(client, m: Message):
    try:
        users = len(await get_served_users())
        chats = len(await get_served_chats())
    except Exception:
        users = chats = 0
    up, _, _, _ = await sys_stats()
    mention = m.from_user.mention if m.from_user else "User"

    if m.chat.type == ChatType.PRIVATE:
        try:
            t = await m.reply_text(random.choice(EMOJIOS))
            await asyncio.sleep(0.05)
            await t.delete()
        except Exception:
            pass
        await m.reply_photo(
            photo=IMG,
            caption=START_TXT.format(mention=mention, users=users, chats=chats, uptime=up),
            reply_markup=KB,
        )
        try:
            if m.from_user:
                await add_served_user(m.from_user.id)
        except Exception:
            pass
    else:
        await m.reply_photo(
            photo=IMG,
            caption=f"**Hey {mention}**\nUse /lang to set language.",
            reply_markup=KB,
        )
        try:
            await add_served_chat(m.chat.id)
        except Exception:
            pass


@yashika.on_message(filters.command("help"))
async def help_cmd(client, m: Message):
    await m.reply_photo(photo=IMG, caption=HELP_TXT, reply_markup=KB)


@yashika.on_message(filters.command("ping"))
async def ping_cmd(client, m: Message):
    start = datetime.now()
    up, cpu, ram, disk = await sys_stats()
    msg = await m.reply_text("ᴘɪɴɢɪɴɢ...")
    ms = (datetime.now() - start).microseconds / 1000
    uname = OWNER_USERNAME or "owner"
    await msg.edit_text(
        f"**Yashika alive** 🥀\n`{ms}` ms\n"
        f"CPU: {cpu} | RAM: {ram} | DISK: {disk}\n"
        f"Uptime: {up}\n"
        f"Owner: [link](https://t.me/{uname})",
        disable_web_page_preview=True,
    )


@yashika.on_message(filters.command("stats"))
async def stats_cmd(client, m: Message):
    try:
        users = len(await get_served_users())
        chats = len(await get_served_chats())
    except Exception:
        users = chats = 0
    await m.reply_text(f"**Yashika Stats**\nChats: `{chats}`\nUsers: `{users}`")


@yashika.on_message(filters.command("id"))
async def id_cmd(client, m: Message):
    uid = m.from_user.id if m.from_user else 0
    text = f"**Your ID:** `{uid}`\n**Chat ID:** `{m.chat.id}`\n**Msg ID:** `{m.id}`"
    if m.reply_to_message and m.reply_to_message.from_user:
        text += f"\n**Replied user:** `{m.reply_to_message.from_user.id}`"
    if m.command and len(m.command) > 1:
        try:
            u = await client.get_users(m.command[1])
            text += f"\n**Target:** `{u.id}`"
        except Exception:
            pass
    await m.reply_text(text)


@yashika.on_message(filters.command(["repo"]))
async def repo_cmd(client, m: Message):
    await m.reply_text(
        "**Yashika**\nhttps://github.com/Kartiknishad36/Yashika_chat-1",
        disable_web_page_preview=True,
        reply_markup=KB,
    )
