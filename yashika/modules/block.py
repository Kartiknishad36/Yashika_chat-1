"""Block / unblock users (owner)."""
from pyrogram import filters
from pyrogram.types import Message

from config import OWNER_ID
from yashika import db, yashika

block_col = db.blocked if db is not None else None
BLOCKED = set()


async def is_blocked(uid):
    if uid in BLOCKED:
        return True
    if block_col is not None:
        doc = await block_col.find_one({"user_id": uid})
        return bool(doc)
    return False


@yashika.on_message(filters.command("block") & filters.user(OWNER_ID))
async def block_cmd(_, m: Message):
    if m.reply_to_message and m.reply_to_message.from_user:
        uid = m.reply_to_message.from_user.id
    elif len(m.command) > 1:
        try:
            uid = int(m.command[1])
        except Exception:
            return await m.reply_text("Reply or user id.")
    else:
        return await m.reply_text("Reply or user id.")
    BLOCKED.add(uid)
    if block_col is not None:
        await block_col.update_one({"user_id": uid}, {"$set": {"user_id": uid}}, upsert=True)
    await m.reply_text(f"Blocked `{uid}`")


@yashika.on_message(filters.command("unblock") & filters.user(OWNER_ID))
async def unblock_cmd(_, m: Message):
    if m.reply_to_message and m.reply_to_message.from_user:
        uid = m.reply_to_message.from_user.id
    elif len(m.command) > 1:
        try:
            uid = int(m.command[1])
        except Exception:
            return await m.reply_text("Reply or user id.")
    else:
        return await m.reply_text("Reply or user id.")
    BLOCKED.discard(uid)
    if block_col is not None:
        await block_col.delete_one({"user_id": uid})
    await m.reply_text(f"Unblocked `{uid}`")


@yashika.on_message(filters.private & filters.incoming, group=-2)
async def block_guard(_, m: Message):
    if m.from_user and await is_blocked(m.from_user.id):
        await m.stop_propagation()
