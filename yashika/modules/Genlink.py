"""Invite / group link helpers on main bot."""
import os

from pyrogram import filters
from pyrogram.errors import FloodWait
from pyrogram.types import Message

from config import OWNER_ID
from yashika import yashika


@yashika.on_message(filters.command(["givelink"]))
async def give_link_main(client, message: Message):
    if not message.from_user or message.from_user.id != int(OWNER_ID or 0):
        return await message.reply_text("Owner only.")
    try:
        link = await client.export_chat_invite_link(message.chat.id)
        await message.reply_text(f"**Invite link:**\n{link}")
    except Exception as e:
        await message.reply_text(f"**Error:** `{e}`\nBot ko admin + invite permission chahiye.")


@yashika.on_message(filters.command(["link", "invitelink", "genlink"]))
async def link_main(client, message: Message):
    if not message.from_user or message.from_user.id != int(OWNER_ID or 0):
        return await message.reply_text("Owner only.")

    if len(message.command) < 2:
        # current chat
        try:
            link = await client.export_chat_invite_link(message.chat.id)
            return await message.reply_text(f"**Invite link:**\n{link}")
        except Exception as e:
            return await message.reply_text(
                f"**Error:** `{e}`\nOr use: `/link group_id`"
            )

    group_id = message.command[1]
    file_name = f"group_info_{group_id}.txt"
    try:
        chat = await client.get_chat(int(group_id))
        try:
            invite_link = await client.export_chat_invite_link(chat.id)
        except FloodWait as e:
            wait = getattr(e, "value", 30)
            return await message.reply(f"**FloodWait:** `{wait}`s")
        except Exception:
            invite_link = getattr(chat, "invite_link", None) or "N/A"

        group_data = {
            "id": chat.id,
            "type": str(chat.type),
            "title": chat.title,
            "members_count": chat.members_count,
            "description": chat.description,
            "invite_link": invite_link,
            "is_verified": chat.is_verified,
            "is_restricted": chat.is_restricted,
            "is_creator": chat.is_creator,
            "is_scam": chat.is_scam,
            "is_fake": chat.is_fake,
            "dc_id": chat.dc_id,
            "has_protected_content": chat.has_protected_content,
        }
        with open(file_name, "w", encoding="utf-8") as f:
            for k, v in group_data.items():
                f.write(f"{k}: {v}\n")

        uname = getattr(client.me, "username", None) or "Yashika"
        await client.send_document(
            message.chat.id,
            document=file_name,
            caption=f"**Info for** {chat.title}\n**By:** @{uname}",
        )
    except Exception as e:
        await message.reply(f"**Error:** `{e}`")
    finally:
        if os.path.exists(file_name):
            try:
                os.remove(file_name)
            except Exception:
                pass
