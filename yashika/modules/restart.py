import os, sys
from pyrogram import filters
from pyrogram.types import Message
from config import OWNER_ID
from yashika import yashika

@yashika.on_message(filters.command(["restart", "reboot"]) & filters.user(OWNER_ID))
async def restart_cmd(_, m: Message):
    await m.reply_text("🔄 Restarting Yashika...")
    os.execv(sys.executable, [sys.executable, "-m", "yashika"])
