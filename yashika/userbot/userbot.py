import logging

from pyrogram import Client

import config

LOGGER = logging.getLogger(__name__)


class Userbot:
    def __init__(self):
        self.one = None
        if config.STRING1:
            self.one = Client(
                name="YashikaUserbot",
                api_id=config.API_ID,
                api_hash=config.API_HASH,
                session_string=str(config.STRING1),
                no_updates=False,
                plugins=dict(root="yashika.user"),
            )

    async def start(self):
        if not config.STRING1 or not self.one:
            LOGGER.info("STRING_SESSION not set — id-chatbot skipped")
            return
        LOGGER.info("Starting Yashika id-chatbot...")
        await self.one.start()
        try:
            # Optional auto-join (from env SUPPORT_GRP / UPDATE_CHNL)
            for chat in (
                getattr(config, "SUPPORT_GRP", None),
                getattr(config, "UPDATE_CHNL", None),
            ):
                if not chat:
                    continue
                try:
                    await self.one.join_chat(chat)
                except Exception:
                    pass
            self.one.id = self.one.me.id
            self.one.name = self.one.me.mention
            self.one.username = self.one.me.username
            LOGGER.info(f"Id-chatbot started as {self.one.me.first_name}")
        except Exception as e:
            LOGGER.error(f"id-chatbot start error: {e}")

    async def stop(self):
        LOGGER.info("Stopping Yashika id-chatbot...")
        try:
            if self.one:
                await self.one.stop()
        except Exception:
            pass
