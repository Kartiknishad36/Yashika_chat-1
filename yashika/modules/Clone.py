import logging
from pyrogram import Client, filters
from pyrogram.errors.exceptions.bad_request_400 import AccessTokenExpired, AccessTokenInvalid
from pyrogram.types import BotCommand, Message
import config
from config import API_HASH, API_ID, OWNER_ID
from yashika import CLONE_OWNERS, yashika as app
from yashika import db as mongodb

CLONES = set()
if mongodb is not None:
    cloneownerdb = getattr(mongodb, "cloneownerdb", mongodb["cloneownerdb"] if hasattr(mongodb, "__getitem__") else None)
    clonebotdb = getattr(mongodb, "clonebotdb", None)
    try:
        cloneownerdb = mongodb.cloneownerdb
        clonebotdb = mongodb.clonebotdb
    except Exception:
        cloneownerdb = clonebotdb = None
else:
    cloneownerdb = clonebotdb = None


async def save_clonebot_owner(bot_id, user_id):
    if cloneownerdb is None:
        return
    await cloneownerdb.update_one({"bot_id": bot_id}, {"$set": {"user_id": user_id}}, upsert=True)


@app.on_message(filters.command(["clone", "host", "deploy"]))
async def clone_txt(client, message: Message):
    if clonebotdb is None:
        return await message.reply_text("MongoDB not configured.")
    if len(message.command) < 2:
        return await message.reply_text("Usage: `/clone BOT_TOKEN` from @BotFather")
    bot_token = message.text.split(None, 1)[1].strip()
    mi = await message.reply_text("Checking bot token...")
    try:
        ai = Client(
            name=f"clone_{message.from_user.id}",
            api_id=API_ID,
            api_hash=API_HASH,
            bot_token=bot_token,
            in_memory=True,
            plugins=dict(root="yashika.plugin"),
        )
        await ai.start()
        bot = await ai.get_me()
        CLONE_OWNERS[bot.id] = message.from_user.id
        await save_clonebot_owner(bot.id, message.from_user.id)
        await ai.set_bot_commands([
            BotCommand("start", "start the bot"),
            BotCommand("help", "help menu"),
            BotCommand("ping", "ping"),
        ])
        details = {
            "bot_id": bot.id,
            "user_id": message.from_user.id,
            "name": bot.first_name,
            "token": bot_token,
            "username": bot.username,
        }
        existing = await clonebotdb.find_one({"token": bot_token})
        if existing:
            await mi.edit_text("Already cloned.")
            return
        await clonebotdb.insert_one(details)
        CLONES.add(bot.id)
        try:
            await app.send_message(int(OWNER_ID), f"New clone: @{bot.username}\n{details}")
        except Exception:
            pass
        await mi.edit_text(f"✅ Bot @{bot.username} cloned.")
    except (AccessTokenExpired, AccessTokenInvalid):
        await mi.edit_text("Invalid bot token.")
    except Exception as e:
        logging.exception("clone error")
        await mi.edit_text(f"Error: `{e}`")


@app.on_message(filters.command("cloned"))
async def list_cloned_bots(client, message: Message):
    if clonebotdb is None:
        return await message.reply_text("MongoDB not configured.")
    bots = [b async for b in clonebotdb.find({})]
    if not bots:
        return await message.reply_text("No clones.")
    text = "**Cloned bots:**\n" + "\n".join(
        f"• @{b.get('username','?')} (`{b.get('bot_id')}`)" for b in bots
    )
    await message.reply_text(text)


@app.on_message(filters.command("delclone") & filters.user(OWNER_ID))
async def delete_clone(client, message: Message):
    if clonebotdb is None or len(message.command) < 2:
        return await message.reply_text("Usage: `/delclone bot_id`")
    try:
        bot_id = int(message.command[1])
    except Exception:
        return await message.reply_text("Invalid id")
    await clonebotdb.delete_one({"bot_id": bot_id})
    CLONES.discard(bot_id)
    await message.reply_text("Clone removed.")


async def restart_bots():
    if clonebotdb is None:
        return
    async for bot in clonebotdb.find({}):
        try:
            ai = Client(
                name=f"clone_{bot['bot_id']}",
                api_id=API_ID,
                api_hash=API_HASH,
                bot_token=bot["token"],
                in_memory=True,
                plugins=dict(root="yashika.plugin"),
            )
            await ai.start()
            CLONES.add(bot["bot_id"])
            logging.info(f"Restarted clone {bot.get('username')}")
        except Exception as e:
            logging.error(f"clone restart fail: {e}")
