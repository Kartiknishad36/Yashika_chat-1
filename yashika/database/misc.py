import time
import logging
from pyrogram import filters
import config

try:
    from yashika.database.mongo import pymongodb
except Exception:
    pymongodb = None

LOGGER = logging.getLogger(__name__)

SUDOERS = filters.user()
HAPP = None
_boot_ = time.time()

XCB = ["/", "@", ".", "com", ":", "git", "heroku", "push", "https", "HEAD", "main"]

db = {}
clonedb = {}


def dbb():
    global db, clonedb
    db = {}
    clonedb = {}
    LOGGER.info("Database Initialized.")


def sudo():
    global SUDOERS
    OWNER = config.OWNER_ID
    owners = OWNER if isinstance(OWNER, (list, tuple, set)) else [OWNER]
    if not config.MONGO_URL or pymongodb is None:
        for user_id in owners:
            if user_id:
                SUDOERS.add(int(user_id))
    else:
        try:
            sudoersdb = pymongodb.sudoers
            sudoers = sudoersdb.find_one({"_id": "sudo"})
            if not sudoers:
                sudoersdb.insert_one({"_id": "sudo", "sudoers": []})
                sudoers = []
            else:
                sudoers = sudoers.get("sudoers", [])
            for user_id in owners:
                if user_id and user_id not in sudoers:
                    sudoers.append(user_id)
                    sudoersdb.update_one({"_id": "sudo"}, {"$set": {"sudoers": sudoers}})
            for user_id in sudoers:
                SUDOERS.add(int(user_id))
        except Exception as e:
            LOGGER.error(f"sudo init: {e}")
            for user_id in owners:
                if user_id:
                    SUDOERS.add(int(user_id))
    LOGGER.info(f"Sudoers Loaded: {SUDOERS}")
