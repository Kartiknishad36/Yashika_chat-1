from yashika import db

async def add_served_chat(chat_id: int):
    if db is None:
        return
    try:
        await db.chats.update_one({"chat_id": int(chat_id)}, {"$set": {"chat_id": int(chat_id)}}, upsert=True)
    except Exception:
        pass

async def get_served_chats():
    if db is None:
        return []
    try:
        return [x async for x in db.chats.find({"chat_id": {"$lt": 0}})]
    except Exception:
        return []

async def is_served_chat(chat_id: int):
    if db is None:
        return False
    try:
        return bool(await db.chats.find_one({"chat_id": int(chat_id)}))
    except Exception:
        return False
