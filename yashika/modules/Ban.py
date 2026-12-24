"""Ban / kick / mute tools (Shizu Ban module parity)."""
from pyrogram import filters
from pyrogram.enums import ChatMemberStatus, ChatType
from pyrogram.types import ChatPermissions, Message, ChatPrivileges
from config import OWNER_ID, SUDOERS
from yashika import yashika

ALLOWED = set(SUDOERS or [])
if OWNER_ID:
    ALLOWED.add(int(OWNER_ID))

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

@yashika.on_message(filters.command(["ban", "kick"]))
async def ban_cmd(client, m: Message):
    if not group_only(m) or not await is_admin(client, m.chat.id, m.from_user.id):
        return await m.reply_text("Admin + group only.")
    target = None
    if m.reply_to_message and m.reply_to_message.from_user:
        target = m.reply_to_message.from_user
    elif len(m.command) > 1:
        try:
            target = await client.get_users(m.command[1])
        except Exception:
            return await m.reply_text("User not found.")
    if not target:
        return await m.reply_text("Reply or user id.")
    try:
        await client.ban_chat_member(m.chat.id, target.id)
        await m.reply_text(f"**Banned** {target.mention}")
    except Exception as e:
        await m.reply_text(f"`{e}`")

@yashika.on_message(filters.command("unban"))
async def unban_cmd(client, m: Message):
    if not group_only(m) or not await is_admin(client, m.chat.id, m.from_user.id):
        return
    target = None
    if m.reply_to_message and m.reply_to_message.from_user:
        target = m.reply_to_message.from_user
    elif len(m.command) > 1:
        try:
            target = await client.get_users(m.command[1])
        except Exception:
            return await m.reply_text("User not found.")
    if not target:
        return await m.reply_text("Reply or user id.")
    try:
        await client.unban_chat_member(m.chat.id, target.id)
        await m.reply_text(f"**Unbanned** {target.mention}")
    except Exception as e:
        await m.reply_text(f"`{e}`")

@yashika.on_message(filters.command(["mute"]))
async def mute_cmd(client, m: Message):
    if not group_only(m) or not await is_admin(client, m.chat.id, m.from_user.id):
        return
    if not m.reply_to_message or not m.reply_to_message.from_user:
        return await m.reply_text("Reply to user.")
    u = m.reply_to_message.from_user
    try:
        await client.restrict_chat_member(m.chat.id, u.id, ChatPermissions(can_send_messages=False))
        await m.reply_text(f"**Muted** {u.mention}")
    except Exception as e:
        await m.reply_text(f"`{e}`")

@yashika.on_message(filters.command("unmute"))
async def unmute_cmd(client, m: Message):
    if not group_only(m) or not await is_admin(client, m.chat.id, m.from_user.id):
        return
    if not m.reply_to_message or not m.reply_to_message.from_user:
        return await m.reply_text("Reply to user.")
    u = m.reply_to_message.from_user
    try:
        await client.restrict_chat_member(
            m.chat.id, u.id,
            ChatPermissions(can_send_messages=True, can_send_media_messages=True,
                            can_send_other_messages=True, can_add_web_page_previews=True),
        )
        await m.reply_text(f"**Unmuted** {u.mention}")
    except Exception as e:
        await m.reply_text(f"`{e}`")

@yashika.on_message(filters.command(["promote"]))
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
                can_manage_chat=True, can_delete_messages=True,
                can_restrict_members=True, can_invite_users=True, can_pin_messages=True,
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

@yashika.on_message(filters.command(["purge"]))
async def purge_cmd(client, m: Message):
    if not group_only(m) or not await is_admin(client, m.chat.id, m.from_user.id):
        return
    if not m.reply_to_message:
        return await m.reply_text("Reply from message to purge.")
    try:
        ids = list(range(m.reply_to_message.id, m.id + 1))
        await client.delete_messages(m.chat.id, ids)
    except Exception as e:
        await m.reply_text(f"`{e}`")
