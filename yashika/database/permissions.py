import logging
from functools import wraps
from pyrogram.errors.exceptions.forbidden_403 import ChatWriteForbidden
from pyrogram.types import Message
from config import SUDOERS
from yashika import yashika


async def member_permissions(chat_id: int, user_id: int):
    perms = []
    try:
        member = await yashika.get_chat_member(chat_id, user_id)
    except Exception:
        return perms
    if getattr(member, "can_post_messages", None):
        perms.append("can_post_messages")
    if getattr(member, "can_edit_messages", None):
        perms.append("can_edit_messages")
    if getattr(member, "can_delete_messages", None):
        perms.append("can_delete_messages")
    if getattr(member, "can_restrict_members", None):
        perms.append("can_restrict_members")
    if getattr(member, "can_promote_members", None):
        perms.append("can_promote_members")
    if getattr(member, "can_change_info", None):
        perms.append("can_change_info")
    if getattr(member, "can_invite_users", None):
        perms.append("can_invite_users")
    if getattr(member, "can_pin_messages", None):
        perms.append("can_pin_messages")
    if getattr(member, "can_manage_video_chats", None):
        perms.append("can_manage_video_chats")
    return perms


async def authorised(func, subFunc2, client, message, *args, **kwargs):
    chatID = message.chat.id
    try:
        await func(client, message, *args, **kwargs)
    except ChatWriteForbidden:
        await yashika.leave_chat(chatID)
    except Exception as e:
        logging.exception(e)
        try:
            await message.reply_text(str(getattr(e, "MESSAGE", e)))
        except Exception:
            pass
    return subFunc2


async def unauthorised(message: Message, permission, subFunc2, bot_lacking_permission=False):
    chatID = message.chat.id
    if bot_lacking_permission:
        text = f"I don't have permission: __{permission}__"
    else:
        text = f"You don't have permission: __{permission}__"
    try:
        await message.reply_text(text)
    except ChatWriteForbidden:
        await yashika.leave_chat(chatID)
    return subFunc2


async def bot_permissions(chat_id: int):
    return await member_permissions(chat_id, yashika.id)


def adminsOnly(permission):
    def subFunc(func):
        @wraps(func)
        async def subFunc2(client, message: Message, *args, **kwargs):
            chatID = message.chat.id
            bot_perms = await bot_permissions(chatID)
            if permission not in bot_perms:
                return await unauthorised(message, permission, subFunc2, bot_lacking_permission=True)
            if not message.from_user:
                if message.sender_chat and message.sender_chat.id == message.chat.id:
                    return await authorised(func, subFunc2, client, message, *args, **kwargs)
                return await unauthorised(message, permission, subFunc2)
            userID = message.from_user.id
            permissions = await member_permissions(chatID, userID)
            sudo_list = SUDOERS if isinstance(SUDOERS, (list, set, tuple)) else []
            if userID not in sudo_list and permission not in permissions:
                return await unauthorised(message, permission, subFunc2)
            return await authorised(func, subFunc2, client, message, *args, **kwargs)
        return subFunc2
    return subFunc
