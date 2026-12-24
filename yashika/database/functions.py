"""AFK / cleanmode / chat helpers (Shizu functions.py parity)."""
from yashika import db

afkdb = db.afk if db is not None else None
cleanmode = db.cleanmode if db is not None else None
chatsdb = db.chats if db is not None else None
usersdb = db.users if db is not None else None


async def is_afk(user_id):
    if afkdb is None:
        return False, {}
    user = await afkdb.find_one({"user_id": user_id})
    return (True, user) if user else (False, {})


async def add_afk(user_id, reason):
    if afkdb is None:
        return
    await afkdb.update_one({"user_id": user_id}, {"$set": {"reason": reason}}, upsert=True)


async def remove_afk(user_id):
    if afkdb is None:
        return
    await afkdb.delete_one({"user_id": user_id})


async def get_afk_users():
    if afkdb is None:
        return []
    return [i async for i in afkdb.find({})]


async def is_cleanmode_on(chat_id: int) -> bool:
    if cleanmode is None:
        return False
    mode = await cleanmode.find_one({"chat_id": chat_id})
    return bool(mode)


async def cleanmode_on(chat_id: int):
    if cleanmode is None:
        return
    if await is_cleanmode_on(chat_id):
        return
    await cleanmode.insert_one({"chat_id": chat_id})


async def cleanmode_off(chat_id: int):
    if cleanmode is None:
        return
    if not await is_cleanmode_on(chat_id):
        return
    await cleanmode.delete_one({"chat_id": chat_id})


async def is_served_chat(chat_id: int) -> bool:
    if chatsdb is None:
        return False
    return bool(await chatsdb.find_one({"chat_id": chat_id}))


async def add_served_chat(chat_id: int):
    if chatsdb is None:
        return
    if await is_served_chat(chat_id):
        return
    await chatsdb.insert_one({"chat_id": chat_id})


async def get_served_chats() -> list:
    if chatsdb is None:
        return []
    return [i async for i in chatsdb.find({"chat_id": {"$lt": 0}})]


async def is_served_user(user_id: int) -> bool:
    if usersdb is None:
        return False
    return bool(await usersdb.find_one({"user_id": user_id}))


async def add_served_user(user_id: int):
    if usersdb is None:
        return
    if await is_served_user(user_id):
        return
    await usersdb.insert_one({"user_id": user_id})


async def get_served_users() -> list:
    if usersdb is None:
        return []
    return [i async for i in usersdb.find({"user_id": {"$gt": 0}})]
