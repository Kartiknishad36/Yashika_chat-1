from yashika import db

async def add_served_user(user_id: int):
    if db is None:
        return
    try:
        await db.users.update_one({"user_id": int(user_id)}, {"$set": {"user_id": int(user_id)}}, upsert=True)
    except Exception:
        pass

async def get_served_users():
    if db is None:
        return []
    try:
        return [x async for x in db.users.find({"user_id": {"$gt": 0}})]
    except Exception:
        return []

async def is_served_user(user_id: int):
    if db is None:
        return False
    try:
        return bool(await db.users.find_one({"user_id": int(user_id)}))
    except Exception:
        return False
