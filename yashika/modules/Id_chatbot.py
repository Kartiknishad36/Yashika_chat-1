import logging
import config
from pyrogram import Client, filters
from pyrogram.types import Message
from config import OWNER_ID
from yashika import yashika as app
from yashika import db as mongodb

if mongodb is not None:
    try:
        idclonebotdb = mongodb.idclonebotdb
    except Exception:
        idclonebotdb = None
else:
    idclonebotdb = None

IDCLONES = set()


@app.on_message(filters.command(["idclone"]) & filters.user(OWNER_ID))
async def idclone_txt(client, message: Message):
    if len(message.command) < 2:
        return await message.reply_text(
            "**ID Clone**\nUsage: `/idclone STRING_SESSION`\nNeeds separate process for full userbot."
        )
    string_session = message.text.split(None, 1)[1].strip()
    mi = await message.reply_text("Checking string session...")
    try:
        ai = Client(
            name="YashikaIDChat",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=string_session,
            in_memory=True,
            plugins=dict(root="yashika.user"),
        )
        await ai.start()
        user = await ai.get_me()
        if idclonebotdb is not None:
            await idclonebotdb.update_one(
                {"user_id": user.id},
                {"$set": {
                    "user_id": user.id,
                    "username": user.username,
                    "name": user.first_name,
                    "session": string_session,
                    "owner": message.from_user.id,
                }},
                upsert=True,
            )
        IDCLONES.add(user.id)
        await mi.edit_text(f"✅ ID-chatbot started as {user.first_name} (`{user.id}`)")
    except Exception as e:
        logging.exception("idclone")
        await mi.edit_text(f"Error: `{e}`")


async def restart_idchatbots():
    if idclonebotdb is None:
        return
    async for doc in idclonebotdb.find({}):
        try:
            ai = Client(
                name=f"idclone_{doc['user_id']}",
                api_id=config.API_ID,
                api_hash=config.API_HASH,
                session_string=doc["session"],
                in_memory=True,
                plugins=dict(root="yashika.user"),
            )
            await ai.start()
            IDCLONES.add(doc["user_id"])
            logging.info(f"ID clone restarted {doc.get('username')}")
        except Exception as e:
            logging.error(f"idclone restart: {e}")
