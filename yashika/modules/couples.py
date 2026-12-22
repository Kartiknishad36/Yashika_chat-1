import random
from datetime import date
from pyrogram import filters
from pyrogram.enums import ChatType
from pyrogram.types import Message
from yashika import db, yashika

couple_col = db.couples if db is not None else None

@yashika.on_message(filters.command(["couple", "couples", "shipping", "lover"]))
async def couples_cmd(client, m: Message):
    if m.chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        return await m.reply_text("Group me use karo.")
    today = str(date.today())
    chat_id = m.chat.id
    if couple_col is not None:
        try:
            doc = await couple_col.find_one({"chat_id": chat_id, "date": today})
            if doc and doc.get("a") and doc.get("b"):
                try:
                    a = await client.get_users(doc["a"])
                    b = await client.get_users(doc["b"])
                    return await m.reply_text(
                        f"**💞 Couple of the day**\n\n{a.mention} + {b.mention}\n"
                        f"**Love:** `{doc.get('pct', 99)}%`\n_Locked till midnight_"
                    )
                except Exception:
                    pass
        except Exception:
            pass
    members = []
    try:
        async for mem in client.get_chat_members(chat_id, limit=80):
            if mem.user and not mem.user.is_bot and not mem.user.is_deleted:
                members.append(mem.user)
    except Exception as e:
        return await m.reply_text(f"Error: `{e}`")
    if len(members) < 2:
        return await m.reply_text("Members kam hain.")
    a, b = random.sample(members, 2)
    pct = random.randint(55, 100)
    if couple_col is not None:
        try:
            await couple_col.update_one(
                {"chat_id": chat_id, "date": today},
                {"$set": {"a": a.id, "b": b.id, "pct": pct}},
                upsert=True,
            )
        except Exception:
            pass
    await m.reply_text(
        f"**💞 Couple of the day**\n\n{a.mention} + {b.mention}\n**Love meter:** `{pct}%`"
    )
