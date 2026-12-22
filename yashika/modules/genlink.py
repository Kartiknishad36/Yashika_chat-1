"""Generate invite / chat link."""
from pyrogram import filters
from pyrogram.types import Message

from yashika import yashika


@yashika.on_message(filters.command(["genlink", "invitelink", "link"]))
async def genlink_cmd(client, m: Message):
    try:
        link = await client.export_chat_invite_link(m.chat.id)
        await m.reply_text(f"**Invite link:**\n{link}")
    except Exception as e:
        await m.reply_text(
            f"Failed: `{e}`\nBot ko admin banao with invite permission."
        )
