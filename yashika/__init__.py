import asyncio
import logging
import time

from pyrogram import Client
from pyrogram.enums import ParseMode

import config

try:
    import uvloop
    uvloop.install()
except Exception:
    pass

try:
    asyncio.get_event_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

logging.basicConfig(
    format="[%(asctime)s - %(levelname)s] - %(name)s - %(message)s",
    datefmt="%d-%b-%y %H:%M:%S",
    handlers=[logging.FileHandler("log.txt"), logging.StreamHandler()],
    level=logging.INFO,
)
logging.getLogger("pyrogram").setLevel(logging.ERROR)
LOGGER = logging.getLogger("Yashika")

boot = time.time()
_boot_ = time.time()
OWNER = config.OWNER_ID

mongo = None
db = None

if config.MONGO_URL:
    try:
        from motor.motor_asyncio import AsyncIOMotorClient as MongoCli
        mongo = MongoCli(config.MONGO_URL)
        db = mongo[config.DB_NAME or "yashikaDB"]
        LOGGER.info("MongoDB connected.")
    except Exception as e:
        LOGGER.error(f"MongoDB connect failed: {e}")
        mongo = None
        db = None
else:
    LOGGER.warning("MONGO_URL not set — DB features limited.")


def get_readable_time(seconds: int) -> str:
    count = 0
    ping_time = ""
    time_list = []
    time_suffix_list = ["s", "m", "h", "days"]
    while count < 4:
        count += 1
        if count < 3:
            remainder, result = divmod(seconds, 60)
        else:
            remainder, result = divmod(seconds, 24)
        if seconds == 0 and remainder == 0:
            break
        time_list.append(int(result))
        seconds = int(remainder)
    for i in range(len(time_list)):
        time_list[i] = str(time_list[i]) + time_suffix_list[i]
    if len(time_list) == 4:
        ping_time += time_list.pop() + ", "
    time_list.reverse()
    ping_time += ":".join(time_list)
    return ping_time


class Yashika(Client):
    def __init__(self):
        try:
            asyncio.get_event_loop()
        except RuntimeError:
            asyncio.set_event_loop(asyncio.new_event_loop())
        self.id = 0
        self.name = "Yashika"
        self.username = "YashikaBot"
        self.mention = "Yashika"
        super().__init__(
            name="yashika",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            bot_token=config.BOT_TOKEN,
            in_memory=True,
            parse_mode=ParseMode.HTML,
        )

    async def start(self):
        await super().start()
        self.id = self.me.id
        self.name = self.me.first_name + " " + (self.me.last_name or "")
        self.username = self.me.username or "YashikaBot"
        self.mention = self.me.mention
        LOGGER.info(f"Yashika started as @{self.username} ({self.id})")

    async def stop(self):
        await super().stop()


yashika = Yashika()
app = yashika
