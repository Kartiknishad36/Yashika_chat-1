"""Emoji reactions and simple animations."""
import asyncio
import random

from pyrogram import filters
from pyrogram.types import Message

from yashika import yashika

LOVE = ["❤️", "💕", "💗", "💖", "💘", "💝", "💞"]
ANIM = ["❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "❤️‍🔥"]


@yashika.on_message(filters.command(["emoji", "react"]))
async def emoji_cmd(_, m: Message):
    e = random.choice(LOVE)
    msg = await m.reply_text(e)
    for _ in range(5):
        await asyncio.sleep(0.4)
        try:
            await msg.edit_text(random.choice(ANIM))
        except Exception:
            break
    try:
        await msg.edit_text(random.choice(LOVE) + " ✨")
    except Exception:
        pass


@yashika.on_message(filters.command(["iloveyou"]))
async def love_anim(_, m: Message):
    frames = ["❤️", "❤️❤️", "❤️❤️❤️", "💕💕💕", "I ❤️ YOU"]
    msg = await m.reply_text(frames[0])
    for f in frames[1:]:
        await asyncio.sleep(0.5)
        try:
            await msg.edit_text(f)
        except Exception:
            break
