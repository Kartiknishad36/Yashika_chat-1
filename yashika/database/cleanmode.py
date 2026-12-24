from yashika import db

cleanmode = db.cleanmode if db is not None else None

async def is_cleanmode_on(chat_id):
    if cleanmode is None:
        return False
    mode = await cleanmode.find_one({"chat_id": chat_id})
    return bool(mode)

async def cleanmode_on(chat_id):
    if cleanmode is None:
        return
    await cleanmode.insert_one({"chat_id": chat_id})

async def cleanmode_off(chat_id):
    if cleanmode is None:
        return
    await cleanmode.delete_one({"chat_id": chat_id})
