from os import getenv
from dotenv import load_dotenv
from pyrogram import filters

load_dotenv()


def _int(name: str, default: int = 0) -> int:
    try:
        return int(getenv(name, str(default)) or default)
    except Exception:
        return default


API_ID = int(getenv("API_ID", "25742938") or "25742938")
API_HASH = getenv("API_HASH", "b35b715fe8dc0a58e8048988286fc5b6") or "b35b715fe8dc0a58e8048988286fc5b6"

BOT_TOKEN = getenv("BOT_TOKEN", None)
STRING1 = getenv("STRING_SESSION", None)
DB_NAME = getenv("DB_NAME", "yashikaDB")
MONGO_URL = getenv("MONGO_URL", None)
OWNER_ID = _int("OWNER_ID", 7009601543)
BOT_ID = _int("BOT_ID", 0)
SUPPORT_GRP = getenv("SUPPORT_GRP", "PBX_CHAT")
# Mustjoin / updates channel — https://t.me/Murda_1
UPDATE_CHNL = getenv("UPDATE_CHNL", "Murda_1")
OWNER_USERNAME = getenv("OWNER_USERNAME", "ll_BAD_MUNDA_ll")
TIME_ZONE = getenv("TIME_ZONE", "Asia/Kolkata")
LOG_GROUP_ID = _int("LOG_GROUP_ID", -1002056907061)

_sudo = getenv("SUDOERS", str(OWNER_ID) or "0")
try:
    SUDOERS = list(map(int, _sudo.split()))
except Exception:
    SUDOERS = [OWNER_ID] if OWNER_ID else []

BANNED_USERS = filters.user()

UPSTREAM_REPO = getenv(
    "UPSTREAM_REPO",
    "https://github.com/Kartiknishad36/Yashika_chat-1",
)
UPSTREAM_BRANCH = getenv("UPSTREAM_BRANCH", "main")

MONGO_DB_URI = MONGO_URL
