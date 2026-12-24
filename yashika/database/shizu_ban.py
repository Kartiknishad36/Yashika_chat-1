"""Banned users helper — Yashika (file kept for import compatibility)."""
from yashika import db

bandb = db.banned if db is not None else None


async def is_banned(user_id):
    if bandb is None:
        return False
    return bool(await bandb.find_one({"user_id": user_id}))


async def ban_user(user_id):
    if bandb is None:
        return
    await bandb.update_one({"user_id": user_id}, {"$set": {"user_id": user_id}}, upsert=True)


async def unban_user(user_id):
    if bandb is None:
        return
    await bandb.delete_one({"user_id": user_id})
