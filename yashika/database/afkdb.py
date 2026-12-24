from yashika import db

afkdb = db.afk if db is not None else None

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
