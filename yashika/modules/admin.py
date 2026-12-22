"""Group admin tools — pure Pyrogram."""
from pyrogram import filters
from pyrogram.enums import ChatMemberStatus, ChatType
from pyrogram.types import Message, ChatPermissions

from config import OWNER_ID, SUDOERS
from yashika import yashika

ALLOWED = set(SUDOERS or [])
if OWNER_ID:
    ALLOWED.add(int(OWNER_ID))


async def is_admin(client, chat_id, user_id) -> bool:
    if user_id in ALLOWED:
        return True
    try:
        m = await client.get_chat_member(chat_id, user_id)
        return m.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)
    except Exception:
        return False


def group_only(m: Message) -> bool:
    return bool(m.chat and m.chat.type in (ChatType.GROUP, ChatType.SUPERGROUP))


@yashika.on_message(filters.command(["ban", "kick"]))
async def ban_cmd(client, m: Message):
    if not group_only(m):
        return await m.reply_text("Group only.")
    if not await is_admin(client, m.chat.id, m.from_user.id):
        return await m.reply_text("Admin only.")
    target = None
    if m.reply_to_message and m.reply_to_message.from_user:
        target = m.reply_to_message.from_user
    elif len(m.command) > 1:
        try:
            target = await client.get_users(m.command[1])
        except Exception:
            return await m.reply_text("User not found.")
    if not target:
        return await m.reply_text("Reply ya user id do.")
    try:
        await client.ban_chat_member(m.chat.id, target.id)
        await m.reply_text(f"**Banned** {target.mention}")
    except Exception as e:
        await m.reply_text(f"Failed: `{e}`")


@yashika.on_message(filters.command("unban"))
async def unban_cmd(client, m: Message):
    if not group_only(m):
        return await m.reply_text("Group only.")
    if not await is_admin(client, m.chat.id, m.from_user.id):
        return await m.reply_text("Admin only.")
    target = None
    if m.reply_to_message and m.reply_to_message.from_user:
        target = m.reply_to_message.from_user
    elif len(m.command) > 1:
        try:
            target = await client.get_users(m.command[1])
        except Exception:
            return await m.reply_text("User not found.")
    if not target:
        return await m.reply_text("Reply ya user id do.")
    try:
        await client.unban_chat_member(m.chat.id, target.id)
        await m.reply_text(f"**Unbanned** {target.mention}")
    except Exception as e:
        await m.reply_text(f"Failed: `{e}`")


@yashika.on_message(filters.command(["mute", "tmute"]))
async def mute_cmd(client, m: Message):
    if not group_only(m):
        return await m.reply_text("Group only.")
    if not await is_admin(client, m.chat.id, m.from_user.id):
        return await m.reply_text("Admin only.")
    if not m.reply_to_message or not m.reply_to_message.from_user:
        return await m.reply_text("Reply to user.")
    u = m.reply_to_message.from_user
    try:
        await client.restrict_chat_member(
            m.chat.id, u.id, ChatPermissions(can_send_messages=False)
        )
        await m.reply_text(f"**Muted** {u.mention}")
    except Exception as e:
        await m.reply_text(f"Failed: `{e}`")


@yashika.on_message(filters.command("unmute"))
async def unmute_cmd(client, m: Message):
    if not group_only(m):
        return await m.reply_text("Group only.")
    if not await is_admin(client, m.chat.id, m.from_user.id):
        return await m.reply_text("Admin only.")
    if not m.reply_to_message or not m.reply_to_message.from_user:
        return await m.reply_text("Reply to user.")
    u = m.reply_to_message.from_user
    try:
        await client.restrict_chat_member(
            m.chat.id,
            u.id,
            ChatPermissions(
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True,
            ),
        )
        await m.reply_text(f"**Unmuted** {u.mention}")
    except Exception as e:
        await m.reply_text(f"Failed: `{e}`")


@yashika.on_message(filters.command(["purge", "del"]))
async def purge_cmd(client, m: Message):
    if not group_only(m):
        return
    if not await is_admin(client, m.chat.id, m.from_user.id):
        return await m.reply_text("Admin only.")
    if not m.reply_to_message:
        return await m.reply_text("Reply from message to purge.")
    try:
        msg_ids = list(range(m.reply_to_message.id, m.id + 1))
        await client.delete_messages(m.chat.id, msg_ids)
    except Exception as e:
        await m.reply_text(f"Purge error: `{e}`")


@yashika.on_message(filters.command("pin"))
async def pin_cmd(client, m: Message):
    if not group_only(m) or not await is_admin(client, m.chat.id, m.from_user.id):
        return
    if not m.reply_to_message:
        return await m.reply_text("Reply to pin.")
    try:
        await m.reply_to_message.pin(disable_notification=False)
        await m.reply_text("Pinned ✅")
    except Exception as e:
        await m.reply_text(f"`{e}`")


@yashika.on_message(filters.command("unpin"))
async def unpin_cmd(client, m: Message):
    if not group_only(m) or not await is_admin(client, m.chat.id, m.from_user.id):
        return
    try:
        if m.reply_to_message:
            await m.reply_to_message.unpin()
        else:
            await client.unpin_all_chat_messages(m.chat.id)
        await m.reply_text("Unpinned ✅")
    except Exception as e:
        await m.reply_text(f"`{e}`")
