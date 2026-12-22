import time
from datetime import datetime

import psutil
from pyrogram import filters
from pyrogram.types import Message

from yashika import _boot_, get_readable_time, yashika


@yashika.on_message(filters.command(["ping", "alive", "bot"]))
async def ping_cmd(_, m: Message):
    start = datetime.now()
    msg = await m.reply_text("⚡ Pinging...")
    ms = (datetime.now() - start).microseconds / 1000
    up = get_readable_time(int(time.time() - _boot_))
    cpu = psutil.cpu_percent(interval=0.3)
    ram = psutil.virtual_memory().percent
    await msg.edit_text(
        f"**🌸 Yashika Pong!**\n\n"
        f"➥ `{ms:.0f}` ms\n"
        f"➲ CPU: `{cpu}%`\n"
        f"➲ RAM: `{ram}%`\n"
        f"➲ Uptime: `{up}`\n"
        f"➲ Bot: {yashika.mention}"
    )
