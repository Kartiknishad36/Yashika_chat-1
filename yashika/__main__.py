import os
import asyncio
import importlib
import threading

from flask import Flask
from pyrogram import idle
from pyrogram.types import BotCommand

import config
from yashika import LOGGER, yashika
from yashika.modules import ALL_MODULES


async def boot():
    for mod in ALL_MODULES:
        try:
            importlib.import_module("yashika.modules." + mod)
            LOGGER.info(f"Loaded: {mod}")
        except Exception as e:
            LOGGER.error(f"Failed load {mod}: {e}")

    try:
        from yashika.modules.chatbot import load_replies_cache
        await load_replies_cache()
    except Exception as e:
        LOGGER.error(f"chatbot cache: {e}")

    await yashika.start()

    # Id-chatbot / userbot (STRING_SESSION)
    try:
        from yashika.userbot.userbot import Userbot
        userbot = Userbot()
        await userbot.start()
        if config.STRING1 and getattr(userbot, "one", None):
            try:
                if config.OWNER_ID:
                    await yashika.send_message(
                        int(config.OWNER_ID),
                        "**Id-chatbot also started** 💕",
                    )
            except Exception:
                pass
    except Exception as e:
        LOGGER.error(f"userbot start: {e}")

    try:
        if config.OWNER_ID:
            await yashika.send_message(
                int(config.OWNER_ID),
                f"**🌸 {yashika.mention} is ONLINE**\n"
                f"Modules: `{len(ALL_MODULES)}`\n"
                f"Username: @{yashika.username}",
            )
    except Exception:
        LOGGER.info("Could not DM owner — open bot in Telegram.")

    try:
        await yashika.set_bot_commands(
            [
                BotCommand("start", "Start Yashika"),
                BotCommand("help", "Help menu"),
                BotCommand("ping", "Check bot alive"),
                BotCommand("chatbot", "Enable/disable chat AI"),
                BotCommand("lang", "Set chat language"),
                BotCommand("id", "Get IDs"),
                BotCommand("stats", "Bot stats"),
            ]
        )
    except Exception as e:
        LOGGER.error(f"set_bot_commands: {e}")

    LOGGER.info(f"@{yashika.username} running | modules={ALL_MODULES}")
    await idle()


web = Flask(__name__)


@web.route("/")
def home():
    return "Yashika Chat Bot is running ✅"


@web.route("/health")
def health():
    return "ok", 200


def run_flask():
    port = int(os.getenv("PORT", "8000"))
    web.run(host="0.0.0.0", port=port, threaded=True, use_reloader=False)


if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(boot())
    except KeyboardInterrupt:
        pass
    LOGGER.info("Yashika stopped.")
