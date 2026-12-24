from yashika import db as mongodb

if mongodb is not None:
    cloneownerdb = mongodb.cloneownerdb
    clonebotdb = mongodb.clonebotdb
else:
    cloneownerdb = None
    clonebotdb = None

def get_bot_users_collection(bot_id):
    from yashika import db as mongodb
    return mongodb[f"{bot_id}_users"]

def get_bot_chats_collection(bot_id):
    from yashika import db as mongodb
    return mongodb[f"{bot_id}_chats"]

async def is_served_cuser(bot_id, user_id: int) -> bool:
    if mongodb is None:
        return False
    usersdb = get_bot_users_collection(bot_id)
    user = await usersdb.find_one({"user_id": user_id})
    return bool(user)

async def add_served_cuser(bot_id, user_id: int):
    if mongodb is None:
        return
    usersdb = get_bot_users_collection(bot_id)
    if await is_served_cuser(bot_id, user_id):
        return
    return await usersdb.insert_one({"user_id": user_id})

async def get_served_cusers(bot_id) -> list:
    if mongodb is None:
        return []
    usersdb = get_bot_users_collection(bot_id)
    return await usersdb.find({"user_id": {"$gt": 0}}).to_list(length=None)

async def is_served_cchat(bot_id, chat_id: int) -> bool:
    if mongodb is None:
        return False
    chatsdb = get_bot_chats_collection(bot_id)
    chat = await chatsdb.find_one({"chat_id": chat_id})
    return bool(chat)

async def add_served_cchat(bot_id, chat_id: int):
    if mongodb is None:
        return
    chatsdb = get_bot_chats_collection(bot_id)
    if await is_served_cchat(bot_id, chat_id):
        return
    return await chatsdb.insert_one({"chat_id": chat_id})

async def get_served_cchats(bot_id) -> list:
    if mongodb is None:
        return []
    chatsdb = get_bot_chats_collection(bot_id)
    return await chatsdb.find({"chat_id": {"$lt": 0}}).to_list(length=None)
