import asyncio

from pyrogram import filters
from pyrogram.errors import FloodWait
from pyrogram.types import Message

from config import OWNER_ID
from yashika import yashika
from yashika.database.chats import get_served_chats
from yashika.database.users import get_served_users


@yashika.on_message(filters.command(["broadcast", "gcast"]) & filters.user(OWNER_ID))
async def broadcast_cmd(client, m: Message):
    if not m.reply_to_message and len(m.command) < 2:
        return await m.reply_text("Reply to msg or: /broadcast text")

    status = await m.reply_text("**Broadcasting...**")
    sent = 0
    failed = 0

    chats = await get_served_chats()
    for c in chats:
        cid = c.get("chat_id")
        try:
            if m.reply_to_message:
                await m.reply_to_message.copy(cid)
            else:
                await client.send_message(cid, m.text.split(None, 1)[1])
            sent += 1
        except FloodWait as e:
            await asyncio.sleep(e.value)
        except Exception:
            failed += 1
        await asyncio.sleep(0.05)

    if "-user" in (m.text or ""):
        users = await get_served_users()
        for u in users:
            uid = u.get("user_id")
            try:
                if m.reply_to_message:
                    await m.reply_to_message.copy(uid)
                else:
                    await client.send_message(uid, m.text.split(None, 1)[1])
                sent += 1
            except Exception:
                failed += 1
            await asyncio.sleep(0.05)

    await status.edit_text(f"**Broadcast done**\n✅ {sent}\n❌ {failed}")
