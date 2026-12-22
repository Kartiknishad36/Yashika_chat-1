"""Group utilities: tagall, staff, zombies."""
import asyncio

from pyrogram import filters
from pyrogram.enums import ChatMemberStatus, ChatMembersFilter, ChatType
from pyrogram.types import Message

from config import OWNER_ID, SUDOERS
from yashika import yashika

ALLOWED = set(SUDOERS or [])
if OWNER_ID:
    ALLOWED.add(int(OWNER_ID))

TAG_RUNNING = {}


async def is_admin(client, chat_id, uid):
    if uid in ALLOWED:
        return True
    try:
        m = await client.get_chat_member(chat_id, uid)
        return m.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)
    except Exception:
        return False


@yashika.on_message(filters.command(["tagall", "tag"]))
async def tagall_cmd(client, m: Message):
    if m.chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        return await m.reply_text("Group only.")
    if not await is_admin(client, m.chat.id, m.from_user.id):
        return await m.reply_text("Admin only.")
    if TAG_RUNNING.get(m.chat.id):
        return await m.reply_text("Already running. `/tagallstop`")
    extra = m.text.split(None, 1)[1] if len(m.command) > 1 else ""
    TAG_RUNNING[m.chat.id] = True
    status = await m.reply_text("👥 Tagall start…")
    batch, n = [], 0
    try:
        async for mem in client.get_chat_members(m.chat.id):
            if not TAG_RUNNING.get(m.chat.id):
                break
            u = mem.user
            if not u or u.is_bot:
                continue
            batch.append(f'<a href="tg://user?id={u.id}">{u.first_name or "User"}</a>')
            n += 1
            if len(batch) >= 5:
                text = " ".join(batch)
                if extra:
                    text = extra + "\n" + text
                await m.reply_text(text)
                batch = []
                await asyncio.sleep(1.2)
        if batch and TAG_RUNNING.get(m.chat.id):
            text = " ".join(batch)
            if extra:
                text = extra + "\n" + text
            await m.reply_text(text)
        await status.edit_text(f"✅ Tagged `{n}` members")
    except Exception as e:
        await status.edit_text(f"Error: `{e}`")
    finally:
        TAG_RUNNING[m.chat.id] = False


@yashika.on_message(filters.command(["tagallstop", "tagstop"]))
async def tagstop(_, m: Message):
    TAG_RUNNING[m.chat.id] = False
    await m.reply_text("🛑 Tagall stopped.")


@yashika.on_message(filters.command(["staff", "admins", "tagadmins"]))
async def staff_cmd(client, m: Message):
    if m.chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        return await m.reply_text("Group only.")
    lines = []
    async for mem in client.get_chat_members(m.chat.id, filter=ChatMembersFilter.ADMINISTRATORS):
        u = mem.user
        if u and not u.is_bot:
            lines.append(f'• <a href="tg://user?id={u.id}">{u.first_name}</a>')
    if not lines:
        return await m.reply_text("No admins.")
    await m.reply_text("**🛡 Admins**\n" + "\n".join(lines))


@yashika.on_message(filters.command(["zombies", "gzombies"]))
async def zombies_cmd(client, m: Message):
    if m.chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        return
    if not await is_admin(client, m.chat.id, m.from_user.id):
        return await m.reply_text("Admin only.")
    deleted = 0
    status = await m.reply_text("🔍 Scanning deleted accounts…")
    async for mem in client.get_chat_members(m.chat.id):
        u = mem.user
        if u and u.is_deleted:
            try:
                await client.ban_chat_member(m.chat.id, u.id)
                await client.unban_chat_member(m.chat.id, u.id)
                deleted += 1
            except Exception:
                pass
    await status.edit_text(f"🧹 Removed `{deleted}` deleted accounts.")
