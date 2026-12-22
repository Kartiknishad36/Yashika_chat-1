import random

from pyrogram import filters
from pyrogram.types import Message

from yashika import yashika

QUOTES = [
    "Zindagi ek safar hai suhana 🌸",
    "Dil se jo baat nikalti hai asar rakhti hai.",
    "Khud pe yakeen rakho.",
    "Har raat ke baad savera hota hai.",
    "Smile — it's free therapy.",
]

JOKES = [
    "Teacher: Late kyun aaye?\nStudent: Sapne me road pe traffic tha 😂",
    "Doctor: Aapko virus hai.\nPatient: Windows ya Android? 🤡",
    "Girlfriend: Time nikal ke mil.\nBoy: Time machine nahi hu 😅",
]

SHAYARI = [
    "Teri muskaan me meri duniya bas jaati hai 💕",
    "Dil ki baat labon tak aati hai, labon tak aake ruk jaati hai 🌸",
    "Tumhare bina adhoori si lagti hai ye raahen.",
]


@yashika.on_message(filters.command(["quote", "quotes"]))
async def quote_cmd(_, m: Message):
    await m.reply_text(f"**Quote**\n\n_{random.choice(QUOTES)}_")


@yashika.on_message(filters.command(["joke", "jokes"]))
async def joke_cmd(_, m: Message):
    await m.reply_text(f"**Joke** 😂\n\n{random.choice(JOKES)}")


@yashika.on_message(filters.command(["shayari", "love"]))
async def shayari_cmd(_, m: Message):
    await m.reply_text(f"**Shayari** 🌸\n\n{random.choice(SHAYARI)}")


@yashika.on_message(filters.command(["couple", "couples", "ship", "shipping"]))
async def couple_cmd(client, m: Message):
    if m.chat.type.name not in ("GROUP", "SUPERGROUP"):
        return await m.reply_text("Group me use karo.")
    try:
        members = []
        async for mem in client.get_chat_members(m.chat.id, limit=50):
            if mem.user and not mem.user.is_bot:
                members.append(mem.user)
        if len(members) < 2:
            return await m.reply_text("Members kam hain.")
        a, b = random.sample(members, 2)
        pct = random.randint(40, 100)
        await m.reply_text(
            f"**Couple of the day** 💞\n\n"
            f"{a.mention} + {b.mention}\n"
            f"**Love meter:** `{pct}%`"
        )
    except Exception as e:
        await m.reply_text(f"Error: `{e}`")
