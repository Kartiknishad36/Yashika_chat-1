from motor.motor_asyncio import AsyncIOMotorClient as MongoClient
from config import MONGO_URL

db = None

if MONGO_URL is not None:
    mongo = MongoClient(MONGO_URL)
    db = mongo.ChatBot
    usersdb = db.users
    blockeddb = db.block
    modedb = db.mode
    filtersdb = db.filters
    modelist = {}

    async def is_served_user(user_id: int) -> bool:
        user = await usersdb.find_one({"user_id": user_id})
        return bool(user)

    async def get_served_users() -> list:
        users_list = []
        async for user in usersdb.find({"user_id": {"$gt": 0}}):
            users_list.append(user)
        return users_list

    async def add_served_user(user_id: int):
        if await is_served_user(user_id):
            return
        return await usersdb.insert_one({"user_id": user_id})

    async def get_banned_users() -> list:
        results = []
        async for user in blockeddb.find({"user_id": {"$gt": 0}}):
            results.append(user["user_id"])
        return results

    async def get_banned_count() -> int:
        users = await blockeddb.find({"user_id": {"$gt": 0}}).to_list(length=100000)
        return len(users)

    async def is_banned_user(user_id: int) -> bool:
        return bool(await blockeddb.find_one({"user_id": user_id}))

    async def add_banned_user(user_id: int):
        if await is_banned_user(user_id):
            return
        return await blockeddb.insert_one({"user_id": user_id})

    async def remove_banned_user(user_id: int):
        if not await is_banned_user(user_id):
            return
        return await blockeddb.delete_one({"user_id": user_id})

    async def is_group() -> bool:
        chat_id = 123
        mode = modelist.get(chat_id)
        if not mode:
            user = await modedb.find_one({"chat_id": chat_id})
            if not user:
                modelist[chat_id] = False
                return False
            modelist[chat_id] = True
            return True
        return mode

    async def group_on():
        chat_id = 123
        modelist[chat_id] = True
        user = await modedb.find_one({"chat_id": chat_id})
        if not user:
            return await modedb.insert_one({"chat_id": chat_id})

    async def group_off():
        chat_id = 123
        modelist[chat_id] = False
        user = await modedb.find_one({"chat_id": chat_id})
        if user:
            return await modedb.delete_one({"chat_id": chat_id})
else:
    async def is_group() -> bool:
        return False

    async def is_banned_user(user_id: int) -> bool:
        return False

    async def add_served_user(user_id: int):
        return True

    async def get_served_users() -> list:
        return []

    async def get_banned_users() -> list:
        return []

    async def add_banned_user(user_id: int):
        return

    async def remove_banned_user(user_id: int):
        return
