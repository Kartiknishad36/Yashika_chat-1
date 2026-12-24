"""Chat learning storage — uses YOUR MONGO_URL only."""
from motor.motor_asyncio import AsyncIOMotorClient as MongoCli

import config

chatai = None
storeai = None

if config.MONGO_URL:
    try:
        _client = MongoCli(config.MONGO_URL)
        _db = _client[config.DB_NAME or "yashikaDB"]
        chatai = _db.Word.WordDb
        storeai = _db.Word.NewWordDb
    except Exception:
        chatai = None
        storeai = None
