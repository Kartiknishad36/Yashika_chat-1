from pyrogram import filters
from pyrogram.types import Message
from config import OWNER_ID
from yashika import yashika
from yashika.modules.helpers import mongo

@yashika.on_message(filters.command(["block"]) & filters.user(OWNER_ID))
async def block_func(_, message: Message):
    if message.reply_to_message and message.reply_to_message.from_user:
        uid = message.reply_to_message.from_user.id
    elif len(message.command) > 1:
        try:
            uid = int(message.command[1])
        except Exception:
            return await message.reply_text("Reply or user id.")
    else:
        return await message.reply_text("Reply to user or give user id.")
    try:
        if await mongo.is_banned_user(uid):
            return await message.reply_text("Already blocked.")
        await mongo.add_banned_user(uid)
        await message.reply_text(f"Blocked `{uid}`")
        try:
            await yashika.send_message(uid, "You're banned from using this bot by admin.")
        except Exception:
            pass
    except Exception as e:
        await message.reply_text(f"Error: `{e}`")

@yashika.on_message(filters.command(["unblock"]) & filters.user(OWNER_ID))
async def unblock_func(_, message: Message):
    if message.reply_to_message and message.reply_to_message.from_user:
        uid = message.reply_to_message.from_user.id
    elif len(message.command) > 1:
        try:
            uid = int(message.command[1])
        except Exception:
            return await message.reply_text("Reply or user id.")
    else:
        return await message.reply_text("Reply to user or give user id.")
    try:
        if not await mongo.is_banned_user(uid):
            return await message.reply_text("Not blocked.")
        await mongo.remove_banned_user(uid)
        await message.reply_text(f"Unblocked `{uid}`")
        try:
            await yashika.send_message(uid, "You're unbanned. You can use the bot again.")
        except Exception:
            pass
    except Exception as e:
        await message.reply_text(f"Error: `{e}`")
