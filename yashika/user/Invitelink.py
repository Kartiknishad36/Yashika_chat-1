import os

from pyrogram import Client, filters
from pyrogram.errors import FloodWait
from pyrogram.types import Message

from config import OWNER_ID

try:
    from yashika.user.helpers.cowner import is_owner
except Exception:

    async def is_owner(clone_id, user_id):
        try:
            return int(user_id) == int(OWNER_ID)
        except Exception:
            return False


def _owner_only(filters_user):
    """OWNER_ID filter helper."""
    try:
        return filters.user(int(OWNER_ID))
    except Exception:
        return filters.user(0)


@Client.on_message(filters.command("givelink") & _owner_only(OWNER_ID))
async def give_link_command(client: Client, message: Message):
    user_id = message.from_user.id if message.from_user else 0
    try:
        clone_id = (await client.get_me()).id
    except Exception:
        clone_id = 0

    if not await is_owner(clone_id, user_id):
        await message.reply_text("You don't have permission to use this command on this bot.")
        return

    try:
        link = await client.export_chat_invite_link(message.chat.id)
        await message.reply_text(f"**Here's the invite link for this chat:**\n\n{link}")
    except Exception as e:
        await message.reply_text(f"**Error:** `{e}`")


@Client.on_message(
    filters.command(["link", "invitelink"], prefixes=["/", "!", "%", ",", ".", "@", "#"])
    & _owner_only(OWNER_ID)
)
async def link_command_handler(client: Client, message: Message):
    user_id = message.from_user.id if message.from_user else 0
    try:
        clone_id = (await client.get_me()).id
    except Exception:
        clone_id = 0

    if not await is_owner(clone_id, user_id):
        await message.reply_text("You don't have permission to use this command on this bot.")
        return

    if len(message.command) != 2:
        await message.reply("**Invalid usage. Correct format:** `/link group_id`")
        return

    group_id = message.command[1]
    file_name = f"group_info_{group_id}.txt"

    try:
        chat = await client.get_chat(int(group_id))
        if chat is None:
            await message.reply("**Unable to get information for the specified group ID.**")
            return

        try:
            invite_link = await client.export_chat_invite_link(chat.id)
        except FloodWait as e:
            wait = getattr(e, "value", getattr(e, "x", 30))
            await message.reply(f"**FloodWait:** `{wait}` seconds. Try again later.")
            return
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

        with open(file_name, "w", encoding="utf-8") as file:
            for key, value in group_data.items():
                file.write(f"{key}: {value}\n")

        uname = getattr(client.me, "username", None) or "Yashika"
        await client.send_document(
            chat_id=message.chat.id,
            document=file_name,
            caption=(
                f"**Here is the information for**\n{chat.title}\n\n"
                f"**Scraped by:** @{uname}"
            ),
        )

    except Exception as e:
        await message.reply(f"**Error:** `{e}`")

    finally:
        if os.path.exists(file_name):
            try:
                os.remove(file_name)
            except Exception:
                pass
