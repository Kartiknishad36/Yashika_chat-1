"""Extra ban tools: warn, promote/demote."""
from pyrogram import filters
from pyrogram.enums import ChatMemberStatus, ChatType
from pyrogram.types import Message, ChatPrivileges

from config import OWNER_ID, SUDOERS
from yashika import db, yashika

ALLOWED = set(SUDOERS or [])
if OWNER_ID:
    ALLOWED.add(int(OWNER_ID))

warn_col = db.warns if db is not None else None
WARN_MEM = {}


async def is_admin(client, chat_id, user_id):
    if user_id in ALLOWED:
        return True
    try:
        m = await client.get_chat_member(chat_id, user_id)
        return m.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)
    except Exception:
        return False


def group_only(m):
    return m.chat and m.chat.type in (ChatType.GROUP, ChatType.SUPERGROUP)


async def get_warns(chat_id, user_id):
    key = f"{chat_id}:{user_id}"
    if key in WARN_MEM:
        return WARN_MEM[key]
    if warn_col is not None:
        doc = await warn_col.find_one({"chat_id": chat_id, "user_id": user_id})
        return (doc or {}).get("count", 0)
    return 0


async def set_warns(chat_id, user_id, count):
    key = f"{chat_id}:{user_id}"
    WARN_MEM[key] = count
    if warn_col is not None:
        await warn_col.update_one(
            {"chat_id": chat_id, "user_id": user_id},
            {"$set": {"count": count}},
            upsert=True,
        )


@yashika.on_message(filters.command("warn"))
async def warn_cmd(client, m: Message):
    if not group_only(m) or not await is_admin(client, m.chat.id, m.from_user.id):
        return
    if not m.reply_to_message or not m.reply_to_message.from_user:
        return await m.reply_text("Reply to user.")
    u = m.reply_to_message.from_user
    c = await get_warns(m.chat.id, u.id) + 1
    await set_warns(m.chat.id, u.id, c)
    reason = m.text.split(None, 1)[1] if len(m.command) > 1 else "No reason"
    await m.reply_text(f"**Warned** {u.mention}\nWarns: `{c}/3`\nReason: {reason}")
    if c >= 3:
        try:
            await client.ban_chat_member(m.chat.id, u.id)
            await set_warns(m.chat.id, u.id, 0)
            await m.reply_text(f"{u.mention} banned (3 warns).")
        except Exception as e:
            await m.reply_text(f"Ban failed: `{e}`")


@yashika.on_message(filters.command(["unwarn", "resetwarn"]))
async def unwarn_cmd(client, m: Message):
    if not group_only(m) or not await is_admin(client, m.chat.id, m.from_user.id):
        return
    if not m.reply_to_message or not m.reply_to_message.from_user:
        return await m.reply_text("Reply to user.")
    u = m.reply_to_message.from_user
    await set_warns(m.chat.id, u.id, 0)
    await m.reply_text(f"Warns reset for {u.mention}")


@yashika.on_message(filters.command("promote"))
async def promote_cmd(client, m: Message):
    if not group_only(m) or not await is_admin(client, m.chat.id, m.from_user.id):
        return
    if not m.reply_to_message or not m.reply_to_message.from_user:
        return await m.reply_text("Reply to user.")
    u = m.reply_to_message.from_user
    try:
        await client.promote_chat_member(
            m.chat.id, u.id,
            privileges=ChatPrivileges(
                can_manage_chat=True,
                can_delete_messages=True,
                can_restrict_members=True,
                can_invite_users=True,
                can_pin_messages=True,
            ),
        )
        await m.reply_text(f"**Promoted** {u.mention}")
    except Exception as e:
        await m.reply_text(f"`{e}`")


@yashika.on_message(filters.command("demote"))
async def demote_cmd(client, m: Message):
    if not group_only(m) or not await is_admin(client, m.chat.id, m.from_user.id):
        return
    if not m.reply_to_message or not m.reply_to_message.from_user:
        return await m.reply_text("Reply to user.")
    u = m.reply_to_message.from_user
    try:
        await client.promote_chat_member(m.chat.id, u.id, privileges=ChatPrivileges())
        await m.reply_text(f"**Demoted** {u.mention}")
    except Exception as e:
        await m.reply_text(f"`{e}`")
