from yashika import db


async def add_served_user(user_id: int):
    if db is None:
        return
    try:
        await db.users.update_one({"user_id": user_id}, {"$set": {"user_id": user_id}}, upsert=True)
    except Exception:
        pass


async def get_served_users():
    if db is None:
        return []
    try:
        return [doc async for doc in db.users.find({"user_id": {"$gt": 0}})]
    except Exception:
        return []
