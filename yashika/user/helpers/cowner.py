"""Clone bot owner helpers — Yashika."""
from config import OWNER_ID
from yashika import db

if db is not None:
    try:
        cloneownerdb = db.clone_owners
    except Exception:
        cloneownerdb = None
else:
    cloneownerdb = None


async def get_clone_owner(bot_id):
    if cloneownerdb is None:
        return None
    try:
        data = await cloneownerdb.find_one({"bot_id": bot_id})
        if data:
            return data.get("user_id")
    except Exception:
        pass
    return None


async def is_owner(bot_id, user_id):
    try:
        uid = int(user_id)
        oid = int(OWNER_ID or 0)
    except Exception:
        return False
    if oid and uid == oid:
        return True
    owner_id = await get_clone_owner(bot_id)
    try:
        return owner_id is not None and int(owner_id) == uid
    except Exception:
        return False


async def set_clone_owner(bot_id, user_id):
    if cloneownerdb is None:
        return False
    try:
        await cloneownerdb.update_one(
            {"bot_id": int(bot_id)},
            {"$set": {"bot_id": int(bot_id), "user_id": int(user_id)}},
            upsert=True,
        )
        return True
    except Exception:
        return False


async def remove_clone_owner(bot_id):
    if cloneownerdb is None:
        return False
    try:
        await cloneownerdb.delete_one({"bot_id": int(bot_id)})
        return True
    except Exception:
        return False
