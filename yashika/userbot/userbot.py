import logging
from pyrogram import Client
import config

LOGGER = logging.getLogger(__name__)


class Userbot(Client):
    def __init__(self):
        self.id = 0
        self.name = "Userbot"
        self.username = None
        super().__init__(
            name="YashikaUserbot",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=config.STRING1,
            in_memory=True,
            plugins=dict(root="yashika.user"),
        )

    async def start(self):
        if not config.STRING1:
            LOGGER.warning("STRING_SESSION not set — id-chatbot skipped")
            return
        await super().start()
        self.id = self.me.id
        self.name = f"{self.me.first_name} {self.me.last_name or ''}".strip()
        self.username = self.me.username
        LOGGER.info(f"Userbot started as {self.name} ({self.id})")

    async def stop(self):
        if self.is_connected:
            await super().stop()
