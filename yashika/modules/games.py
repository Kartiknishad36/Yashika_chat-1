"""Simple games: truth, dare, think."""
import random

from pyrogram import filters
from pyrogram.types import Message

from yashika import yashika

TRUTHS = [
    "Sabse last kisne text kiya tha?",
    "Crush ka naam?",
    "Sabse badi lie jo boli?",
]
DARES = [
    "Group me 'I am a bot' likho",
    "Apni DP change karo 1 min ke liye",
    "Kisi random member ko heart bhejo",
]


@yashika.on_message(filters.command("truth"))
async def truth(_, m: Message):
    await m.reply_text(f"**Truth** 🗣\n{random.choice(TRUTHS)}")


@yashika.on_message(filters.command("dare"))
async def dare(_, m: Message):
    await m.reply_text(f"**Dare** 🔥\n{random.choice(DARES)}")


@yashika.on_message(filters.command(["think", "mean"]))
async def think(_, m: Message):
    await m.reply_text(random.choice([
        "Hmm soch rahi hu... 🤔",
        "Shayad yes?",
        "Definitely no 😂",
        "50-50",
    ]))
