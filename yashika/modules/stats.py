from pyrogram import filters
from pyrogram.types import Message

from yashika import yashika
from yashika.database.chats import get_served_chats
from yashika.database.users import get_served_users


@yashika.on_message(filters.command("stats"))
async def stats_cmd(_, m: Message):
    users = len(await get_served_users())
    chats = len(await get_served_chats())
    await m.reply_text(
        f"**🌸 Yashika Stats**\n\n"
        f"➻ **Users:** `{users}`\n"
        f"➻ **Chats:** `{chats}`\n"
        f"➻ **Bot:** {yashika.mention}"
    )
