import asyncio
import io
import logging
import os
import random
import time
from datetime import datetime
from pathlib import Path

import psutil
from pyrogram import Client, filters
from pyrogram.enums import ChatType, ParseMode
from pyrogram.errors import ChatAdminRequired, FloodWait
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

import config
from config import OWNER_ID, OWNER_USERNAME
from yashika import LOGGER, _boot_, db, get_readable_time
from yashika.database.chats import add_served_chat, get_served_chats
from yashika.database.clonestats import (
    add_served_cchat,
    add_served_cuser,
    get_served_cchats,
    get_served_cusers,
)
from yashika.database.users import add_served_user, get_served_users

try:
    from yashika.plugin.helpers.cowner import is_owner
except Exception:

    async def is_owner(bot_id, user_id):
        try:
            return int(user_id) == int(OWNER_ID or 0)
        except Exception:
            return False

try:
    from yashika.plugin.helpers import (
        ABOUT_BTN,
        ABOUT_READ,
        ADMIN_READ,
        BACK,
        CHATBOT_BACK,
        CHATBOT_READ,
        CLOSE_BTN,
        DEV_OP,
        HELP_BTN,
        HELP_READ,
        HELP_START,
        MUSIC_BACK_BTN,
        PNG_BTN,
        SOURCE_READ,
        START,
        START_BOT,
        TOOLS_DATA_READ,
    )
except Exception:
    START = (
        "**🌸 Hey!**\n\n"
        "I'm **Yashika** AI chatbot.\n"
        "Users: `{}` | Chats: `{}`\n"
        "Uptime: `{}`"
    )
    START_BOT = [
        [InlineKeyboardButton("📢 Channel", url="https://t.me/Murda_1")],
        [InlineKeyboardButton("❓ Help", callback_data="help_back")],
    ]
    HELP_READ = "**Yashika Help**\n/start /help /ping /stats /id /lang /chatbot"
    HELP_BTN = [[InlineKeyboardButton("Close", callback_data="close")]]
    HELP_START = [[InlineKeyboardButton("Help", url="https://t.me/Murda_1")]]
    PNG_BTN = [[InlineKeyboardButton("📢", url="https://t.me/Murda_1")]]
    CLOSE_BTN = [[InlineKeyboardButton("Close", callback_data="close")]]
    SOURCE_READ = "**Yashika** — https://github.com/Kartiknishad36/Yashika_chat-1"
    ABOUT_READ = ADMIN_READ = CHATBOT_READ = TOOLS_DATA_READ = "Yashika"
    ABOUT_BTN = BACK = CHATBOT_BACK = DEV_OP = MUSIC_BACK_BTN = CLOSE_BTN

GSTART = (
    "**ʜᴇʏ ᴅᴇᴀʀ {}**\n\n"
    "**ᴛʜᴀɴᴋs ғᴏʀ sᴛᴀʀᴛ ᴍᴇ ɪɴ ɢʀᴏᴜᴘ.**\n"
    "**ᴄʟɪᴄᴋ /lang ᴛᴏ sᴇᴛ ᴄʜᴀᴛ ʟᴀɴɢᴜᴀɢᴇ.**\n\n"
    "**ᴛʜᴀɴᴋ ʏᴏᴜ — ᴇɴᴊᴏʏ.**"
)

STICKER = [
    "CAACAgUAAx0CepnpNQABAQ0ZZwi4keVWGDS7Zc4Ugl07nazStioAAoYKAAIFp0FW4tWKLEhqx54eBA",
    "CAACAgUAAx0CepnpNQABAQ0bZwi4ty5H4bQFRiADbIDRjvmqrvwAAs8KAAISAAFwVwABdUaWHySE3B4E",
    "CAACAgUAAx0CepnpNQABAQ0aZwi4tLgnRHxBeCGoKYkHaOtihKgAAj4MAAIfJXFXhnQ9Zw3NF_AeBA",
    "CAACAgUAAx0CepnpNQABAQ0cZwi4vvVDhrmnrLZJjKZXwZHm6J8AAogMAAKn83BXvz4RP6rTTEYeBA",
]

EMOJIOS = ["💞", "❤️", "💕", "💘", "💗"]

BOT = "https://files.catbox.moe/6px3gg.jpg"
IMG = [BOT, BOT, BOT]

if db is not None:
    try:
        status_db = db.ChatBotStatusDb.StatusCollection
    except Exception:
        try:
            status_db = db.chatbot_status_db.status
        except Exception:
            try:
                status_db = db.chatbot_status
            except Exception:
                status_db = None
else:
    status_db = None

CLONE_OWNERS = {}
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

IS_BROADCASTING = False
broadcast_lock = asyncio.Lock()


def humanbytes(size: int) -> str:
    if not size:
        return "0 B"
    power = 2**10
    n = 0
    labels = {"0": "B", "1": "KB", "2": "MB", "3": "GB", "4": "TB"}
    while size > power and n < 4:
        size /= power
        n += 1
    return f"{round(size, 2)} {labels[str(n)]}"


async def bot_sys_stats():
    bot_uptime = int(time.time() - (_boot_ or time.time()))
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage("/").percent
    UP = get_readable_time(bot_uptime)
    return UP, f"{cpu}%", f"{mem}%", f"{disk}%"


async def set_default_status(chat_id):
    if status_db is None:
        return
    try:
        if not await status_db.find_one({"chat_id": chat_id}):
            await status_db.insert_one({"chat_id": chat_id, "status": "enabled"})
    except Exception as e:
        LOGGER.error(f"default status {chat_id}: {e}")


@Client.on_message(filters.new_chat_members)
async def welcomejej(client, message: Message):
    chat = message.chat
    bot_id = client.me.id
    try:
        await add_served_cchat(bot_id, message.chat.id)
        await add_served_chat(message.chat.id)
        await set_default_status(message.chat.id)
    except Exception:
        pass

    try:
        chats = len(await get_served_cchats(bot_id))
    except Exception:
        chats = 0

    try:
        for member in message.new_chat_members:
            if member.id != client.me.id:
                continue
            try:
                reply_markup = InlineKeyboardMarkup(
                    [[InlineKeyboardButton("sᴇʟᴇᴄᴛ ʟᴀɴɢᴜᴀɢᴇ", callback_data="choose_lang")]]
                )
                await message.reply_text(
                    "**тнαикѕ ꜰᴏʀ ᴀᴅᴅɪɴɢ ᴍᴇ ɪɴ ᴛʜɪꜱ ɢʀᴏᴜᴩ.**\n\n"
                    "**ᴋɪɴᴅʟʏ sᴇʟᴇᴄᴛ ʙᴏᴛ ʟᴀɴɢᴜᴀɢᴇ ʙʏ /lang**",
                    reply_markup=reply_markup,
                )
            except Exception:
                pass

            try:
                invitelink = await client.export_chat_invite_link(message.chat.id)
                link = f"[ɢᴇᴛ ʟɪɴᴋ]({invitelink})"
            except ChatAdminRequired:
                link = "No Link"
            except Exception:
                link = "No Link"

            chat_photo = BOT
            try:
                if chat.photo:
                    groups_photo = await client.download_media(
                        chat.photo.big_file_id, file_name=f"chatpp{chat.id}.png"
                    )
                    if groups_photo:
                        chat_photo = groups_photo
            except Exception:
                pass

            try:
                count = await client.get_chat_members_count(chat.id)
            except Exception:
                count = "?"

            username = chat.username if chat.username else "Private Group"
            adder = message.from_user.mention if message.from_user else "Unknown"
            msg = (
                f"**🎉 Chatbot added in a #NEW_GROUP**\n\n"
                f"**Chat:** {chat.title}\n"
                f"**ID:** `{chat.id}`\n"
                f"**Username:** @{username}\n"
                f"**Link:** {link}\n"
                f"**Members:** {count}\n"
                f"**Added by:** {adder}\n\n"
                f"**Total chats:** {chats}"
            )

            try:
                owner_id = CLONE_OWNERS.get(bot_id) or OWNER_ID
                if owner_id:
                    kb = None
                    if message.from_user:
                        kb = InlineKeyboardMarkup(
                            [[InlineKeyboardButton(
                                f"{message.from_user.first_name}",
                                user_id=message.from_user.id,
                            )]]
                        )
                    await client.send_photo(
                        int(owner_id), photo=chat_photo, caption=msg, reply_markup=kb
                    )
            except Exception as e:
                LOGGER.error(f"welcome notify: {e}")
    except Exception as e:
        LOGGER.error(f"welcomejej: {e}")


@Client.on_message(filters.command(["ls"]) & filters.user(int(OWNER_ID or 0)))
async def ls(client: Client, m: Message):
    cat = "".join(m.text.split(maxsplit=1)[1:]) if m.text else ""
    path = cat or os.getcwd()
    if not os.path.exists(path):
        return await m.reply_text(f"No such path: `{cat}`")

    path = Path(cat) if cat else Path(os.getcwd())
    if os.path.isdir(path):
        msg = f"Folders and Files in `{path}`:\n"
        files = folders = ""
        for contents in sorted(os.listdir(path)):
            catpath = os.path.join(path, contents)
            if os.path.isdir(catpath):
                folders += f"📁`{contents}`\n"
            elif str(contents).endswith((".mp3", ".flac", ".wav", ".m4a")):
                files += f"🎵`{contents}`\n"
            elif str(contents).endswith((".mkv", ".mp4", ".webm", ".avi", ".mov")):
                files += f"🎞`{contents}`\n"
            elif str(contents).endswith((".zip", ".tar", ".rar")):
                files += f"🗜`{contents}`\n"
            elif str(contents).endswith((".jpg", ".jpeg", ".png", ".gif")):
                files += f"🖼`{contents}`\n"
            else:
                files += f"📄`{contents}`\n"
        msg = msg + folders + files if files or folders else f"{msg}__empty__"
    else:
        size = os.stat(path).st_size
        msg = (
            f"**Location:** `{path}`\n"
            f"**Size:** `{humanbytes(size)}`\n"
            f"**Modified:** `{time.ctime(os.path.getmtime(path))}`\n"
        )

    if len(msg) > 4096:
        with io.BytesIO(str.encode(msg)) as out_file:
            out_file.name = "ls.txt"
            await m.reply_document(out_file, caption=str(path))
    else:
        await m.reply_text(msg)


@Client.on_message(filters.command(["start", "aistart"]))
async def start(client: Client, m: Message):
    bot_id = client.me.id
    try:
        users = len(await get_served_cusers(bot_id))
        chats = len(await get_served_cchats(bot_id))
    except Exception:
        users = chats = 0

    if m.chat.type == ChatType.PRIVATE:
        try:
            accha = await m.reply_text(text=random.choice(EMOJIOS))
            await accha.edit("**__❤️__**")
            await asyncio.sleep(0.05)
            await accha.delete()
        except Exception:
            pass

        try:
            umm = await m.reply_sticker(sticker=random.choice(STICKER))
        except Exception:
            umm = None

        chat_photo = BOT
        if m.chat.photo:
            try:
                userss_photo = await client.download_media(m.chat.photo.big_file_id)
                if umm:
                    await umm.delete()
                if userss_photo:
                    chat_photo = userss_photo
            except Exception:
                chat_photo = BOT

        UP, CPU, RAM, DISK = await bot_sys_stats()
        try:
            cap = START.format(users, chats, UP)
        except Exception:
            cap = f"**Yashika**\nUsers: `{users}` | Chats: `{chats}`\nUptime: `{UP}`"

        await m.reply_photo(
            photo=chat_photo,
            caption=cap,
            reply_markup=InlineKeyboardMarkup(START_BOT),
        )

        try:
            await add_served_cuser(bot_id, m.chat.id)
            await add_served_user(m.chat.id)
        except Exception:
            pass

        try:
            owner_id = CLONE_OWNERS.get(bot_id) or OWNER_ID
            if owner_id and m.from_user:
                kb = InlineKeyboardMarkup(
                    [[InlineKeyboardButton(f"{m.chat.first_name}", user_id=m.chat.id)]]
                )
                await client.send_photo(
                    int(owner_id),
                    photo=chat_photo,
                    caption=(
                        f"{m.from_user.mention} started bot.\n\n"
                        f"**Name:** {m.chat.first_name}\n"
                        f"**Username:** @{m.chat.username}\n"
                        f"**ID:** {m.chat.id}\n\n"
                        f"**Total users:** {users}"
                    ),
                    reply_markup=kb,
                )
        except Exception:
            pass
    else:
        await m.reply_photo(
            photo=random.choice(IMG),
            caption=GSTART.format(m.from_user.mention if m.from_user else "User"),
            reply_markup=InlineKeyboardMarkup(HELP_START),
        )
        try:
            await add_served_cchat(bot_id, m.chat.id)
            await add_served_chat(m.chat.id)
        except Exception:
            pass


@Client.on_message(filters.command("help"))
async def help_cmd(client: Client, m: Message):
    bot_id = client.me.id
    if m.chat.type == ChatType.PRIVATE:
        await m.reply_photo(
            photo=random.choice(IMG),
            caption=HELP_READ,
            reply_markup=InlineKeyboardMarkup(HELP_BTN),
        )
    else:
        await m.reply_photo(
            photo=random.choice(IMG),
            caption="**ʜᴇʏ, ᴘᴍ ᴍᴇ ғᴏʀ ʜᴇʟᴘ ᴄᴏᴍᴍᴀɴᴅs!**",
            reply_markup=InlineKeyboardMarkup(HELP_START),
        )
        try:
            await add_served_cchat(bot_id, m.chat.id)
            await add_served_chat(m.chat.id)
        except Exception:
            pass


@Client.on_message(filters.command("repo"))
async def repo(client: Client, m: Message):
    await m.reply_text(
        text=SOURCE_READ,
        reply_markup=InlineKeyboardMarkup(CLOSE_BTN),
        disable_web_page_preview=True,
    )


@Client.on_message(filters.command("ping"))
async def ping(client: Client, message: Message):
    bot_id = client.me.id
    start = datetime.now()
    UP, CPU, RAM, DISK = await bot_sys_stats()
    loda = await message.reply_photo(photo=random.choice(IMG), caption="ᴘɪɴɢɪɴɢ...")
    ms = (datetime.now() - start).microseconds / 1000
    uname = OWNER_USERNAME or "owner"
    await loda.edit_text(
        text=(
            f"ʜᴇʏ!\n{(await client.get_me()).mention} ᴄʜᴀᴛʙᴏᴛ ɪꜱ ᴀʟɪᴠᴇ 🥀\n\n"
            f"**➥** `{ms}` ms\n"
            f"**➲ ᴄᴘᴜ:** {CPU}\n"
            f"**➲ ʀᴀᴍ:** {RAM}\n"
            f"**➲ ᴅɪsᴋ:** {DISK}\n"
            f"**➲ ᴜᴘᴛɪᴍᴇ »** {UP}\n\n"
            f"||**๏ Yashika — [owner](https://t.me/{uname})**||"
        ),
        reply_markup=InlineKeyboardMarkup(PNG_BTN),
    )
    try:
        if message.chat.type == ChatType.PRIVATE and message.from_user:
            await add_served_cuser(bot_id, message.from_user.id)
            await add_served_user(message.from_user.id)
        else:
            await add_served_cchat(bot_id, message.chat.id)
            await add_served_chat(message.chat.id)
    except Exception:
        pass


@Client.on_message(filters.command("stats"))
async def stats(cli: Client, message: Message):
    bot_id = (await cli.get_me()).id
    try:
        users = len(await get_served_cusers(bot_id))
        chats = len(await get_served_cchats(bot_id))
    except Exception:
        users = chats = 0
    await message.reply_text(
        f"{(await cli.get_me()).mention} Chatbot Stats:\n\n"
        f"➻ **Chats:** {chats}\n"
        f"➻ **Users:** {users}"
    )


@Client.on_message(filters.command("id"))
async def getid(client, message):
    chat = message.chat
    your_id = message.from_user.id if message.from_user else 0
    message_id = message.id
    reply = message.reply_to_message

    text = f"**[Message ID:]({message.link})** `{message_id}`\n"
    text += f"**[Your ID:](tg://user?id={your_id})** `{your_id}`\n"

    if message.command and len(message.command) == 2:
        try:
            split = message.text.split(None, 1)[1].strip()
            user_id = (await client.get_users(split)).id
            text += f"**[User ID:](tg://user?id={user_id})** `{user_id}`\n"
        except Exception:
            return await message.reply_text("This user doesn't exist.", quote=True)

    uname = chat.username or "c"
    text += f"**[Chat ID:](https://t.me/{uname})** `{chat.id}`\n\n"

    if reply and not getattr(reply, "empty", True) and reply.from_user:
        text += f"**[Replied msg ID:]({reply.link})** `{reply.id}`\n"
        text += f"**[Replied user ID:](tg://user?id={reply.from_user.id})** `{reply.from_user.id}`\n\n"

    if reply and reply.forward_from_chat:
        text += (
            f"Forwarded channel {reply.forward_from_chat.title} "
            f"ID `{reply.forward_from_chat.id}`\n\n"
        )

    if reply and reply.sender_chat:
        text += f"Replied chat/channel ID `{reply.sender_chat.id}`"

    await message.reply_text(text, disable_web_page_preview=True, parse_mode=ParseMode.DEFAULT)


@Client.on_message(filters.command(["broadcast", "gcast"]))
async def broadcast_message(client, message):
    global IS_BROADCASTING
    bot_id = (await client.get_me()).id
    user_id = message.from_user.id if message.from_user else 0

    try:
        ok = await is_owner(bot_id, user_id)
    except TypeError:
        ok = await is_owner(bot_id, user_id) if asyncio.iscoroutinefunction(is_owner) else is_owner(bot_id, user_id)
    except Exception:
        ok = int(user_id) == int(OWNER_ID or 0)

    if not ok:
        return await message.reply_text("Owner only.")

    async with broadcast_lock:
        if IS_BROADCASTING:
            return await message.reply_text("Broadcast already running.")

        IS_BROADCASTING = True
        try:
            query = message.text.split(None, 1)[1].strip() if message.text and len(message.text.split()) > 1 else ""
            flags = {
                "-pin": "-pin" in query,
                "-pinloud": "-pinloud" in query,
                "-nogroup": "-nogroup" in query,
                "-user": "-user" in query,
            }

            if message.reply_to_message:
                broadcast_content = message.reply_to_message
                broadcast_type = "reply"
            else:
                for flag in flags:
                    query = query.replace(flag, "").strip()
                if not query:
                    return await message.reply_text(
                        "Provide text or reply. Flags: -pin -pinloud -nogroup -user"
                    )
                broadcast_content = query
                broadcast_type = "text"

            await message.reply_text("**Started broadcasting...**")

            if not flags.get("-nogroup", False):
                sent = pin_count = 0
                try:
                    chats = await get_served_cchats(bot_id)
                except Exception:
                    chats = await get_served_chats()
                for chat in chats or []:
                    chat_id = int(chat.get("chat_id", chat) if isinstance(chat, dict) else chat)
                    if chat_id == message.chat.id:
                        continue
                    try:
                        if broadcast_type == "reply":
                            m = await client.forward_messages(
                                chat_id, message.chat.id, [broadcast_content.id]
                            )
                            m = m[0] if isinstance(m, list) else m
                        else:
                            m = await client.send_message(chat_id, text=broadcast_content)
                        sent += 1
                        if flags.get("-pin") or flags.get("-pinloud"):
                            try:
                                await m.pin(disable_notification=bool(flags.get("-pin")))
                                pin_count += 1
                            except Exception:
                                pass
                    except FloodWait as e:
                        flood_time = int(getattr(e, "value", 5))
                        if flood_time > 200:
                            continue
                        await asyncio.sleep(flood_time)
                    except Exception:
                        continue
                await message.reply_text(
                    f"**Broadcasted to {sent} chats, pinned in {pin_count}.**"
                )

            if flags.get("-user", False):
                susr = 0
                try:
                    users = await get_served_cusers(bot_id)
                except Exception:
                    users = await get_served_users()
                for user in users or []:
                    user_id_u = int(user.get("user_id", user) if isinstance(user, dict) else user)
                    try:
                        if broadcast_type == "reply":
                            await client.forward_messages(
                                user_id_u, message.chat.id, [broadcast_content.id]
                            )
                        else:
                            await client.send_message(user_id_u, text=broadcast_content)
                        susr += 1
                    except FloodWait as e:
                        flood_time = int(getattr(e, "value", 5))
                        if flood_time > 200:
                            continue
                        await asyncio.sleep(flood_time)
                    except Exception:
                        continue
                await message.reply_text(f"**Broadcasted to {susr} users.**")
        finally:
            IS_BROADCASTING = False
