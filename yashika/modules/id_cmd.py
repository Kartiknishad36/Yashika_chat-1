from pyrogram import filters
from pyrogram.types import Message

from yashika import yashika


@yashika.on_message(filters.command("id"))
async def id_cmd(client, m: Message):
    text = f"**Message ID:** `{m.id}`\n"
    if m.from_user:
        text += f"**Your ID:** `{m.from_user.id}`\n"
    text += f"**Chat ID:** `{m.chat.id}`\n"
    if m.reply_to_message and m.reply_to_message.from_user:
        u = m.reply_to_message.from_user
        text += f"**Replied User:** {u.mention}\n**Replied ID:** `{u.id}`\n"
    if len(m.command) > 1:
        try:
            u = await client.get_users(m.command[1])
            text += f"**Target:** {u.mention}\n**Target ID:** `{u.id}`\n"
        except Exception:
            await m.reply_text("User not found.")
            return
    await m.reply_text(text)


@yashika.on_message(filters.command(["info", "whois"]))
async def info_cmd(client, m: Message):
    if m.reply_to_message and m.reply_to_message.from_user:
        u = m.reply_to_message.from_user
    elif len(m.command) > 1:
        try:
            u = await client.get_users(m.command[1])
        except Exception:
            await m.reply_text("User not found.")
            return
    else:
        u = m.from_user
    name = u.first_name + (f" {u.last_name}" if u.last_name else "")
    uname = f"@{u.username}" if u.username else "None"
    text = (
        f"**👤 User Info**\n\n"
        f"**Name:** {name}\n"
        f"**ID:** `{u.id}`\n"
        f"**Username:** {uname}\n"
        f"**Premium:** {'Yes ✅' if u.is_premium else 'No'}\n"
        f"**Bot:** {'Yes' if u.is_bot else 'No'}\n"
        f"**DC:** `{u.dc_id or 'N/A'}`\n"
    )
    await m.reply_text(text)
