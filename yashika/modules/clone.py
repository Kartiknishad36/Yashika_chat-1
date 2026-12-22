from pyrogram import filters
from pyrogram.types import Message
from config import OWNER_ID
from yashika import db, yashika

clone_col = db.clones if db is not None else None

@yashika.on_message(filters.command(["clone", "clonebot"]) & filters.user(OWNER_ID))
async def clone_cmd(_, m: Message):
    if len(m.command) < 2:
        return await m.reply_text("**Clone bot**\nUsage: `/clone BOT_TOKEN`")
    token = m.command[1].strip()
    if clone_col is not None:
        await clone_col.update_one(
            {"token": token},
            {"$set": {"token": token, "owner": m.from_user.id}},
            upsert=True,
        )
    await m.reply_text("✅ Token saved. Use separate Railway service for full second bot instance.")

@yashika.on_message(filters.command(["clones", "listclones"]) & filters.user(OWNER_ID))
async def list_clones(_, m: Message):
    if clone_col is None:
        return await m.reply_text("DB not connected.")
    docs = [d async for d in clone_col.find({})]
    if not docs:
        return await m.reply_text("No clones saved.")
    lines = [f"• `{d.get('token','')[:15]}...`" for d in docs]
    await m.reply_text("**Saved clones:**\n" + "\n".join(lines))
