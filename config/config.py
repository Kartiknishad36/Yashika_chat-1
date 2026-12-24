from os import getenv
from dotenv import load_dotenv
from pyrogram import filters

load_dotenv()


def _int(name: str, default: int = 0) -> int:
    try:
        return int(getenv(name, str(default)) or default)
    except Exception:
        return default


# Required — set in Railway / .env (no hardcoded secrets)
API_ID = _int("API_ID", 0)
API_HASH = getenv("API_HASH", "") or ""
BOT_TOKEN = getenv("BOT_TOKEN", None)
STRING1 = getenv("STRING_SESSION", None)

DB_NAME = getenv("DB_NAME", "yashikaDB")
MONGO_URL = getenv("MONGO_URL", None)
OWNER_ID = _int("OWNER_ID", 0)
BOT_ID = _int("BOT_ID", 0)

SUPPORT_GRP = getenv("SUPPORT_GRP", "Murda_1")
UPDATE_CHNL = getenv("UPDATE_CHNL", "Murda_1")
OWNER_USERNAME = getenv("OWNER_USERNAME", "")
TIME_ZONE = getenv("TIME_ZONE", "Asia/Kolkata")
LOG_GROUP_ID = _int("LOG_GROUP_ID", 0)

_sudo = getenv("SUDOERS", str(OWNER_ID) if OWNER_ID else "0")
try:
    SUDOERS = [int(x) for x in _sudo.split() if x.strip()]
except Exception:
    SUDOERS = [OWNER_ID] if OWNER_ID else []

BANNED_USERS = filters.user()

UPSTREAM_REPO = getenv(
    "UPSTREAM_REPO",
    "https://github.com/Kartiknishad36/Yashika_chat-1",
)
UPSTREAM_BRANCH = getenv("UPSTREAM_BRANCH", "main")

MONGO_DB_URI = MONGO_URL
