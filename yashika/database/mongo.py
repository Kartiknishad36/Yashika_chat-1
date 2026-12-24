from motor.motor_asyncio import AsyncIOMotorClient as MongoClient
from config import MONGO_URL

if MONGO_URL:
    mongo = MongoClient(MONGO_URL)
    db = mongo.YASHIKA
else:
    mongo = None
    db = None
