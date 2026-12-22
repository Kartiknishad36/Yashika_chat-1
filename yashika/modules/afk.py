from datetime import datetime

from pyrogram import filters
from pyrogram.types import Message

from yashika import db, yashika

afk_col = db.afk if db is not None else None
AFK_MEM = {}


async def set_afk(uid, reason):
    AFK_MEM[uid] = {"reason": reason, "time": datetime.now()}
    if afk_col is not None:
        await afk_col.update_one(
            {"user_id": uid},
            {"$set": {"reason": reason, "time": datetime.now().isoformat()}},
            upsert=True,
        )


async def clear_afk(uid):
    AFK_MEM.pop(uid, None)
    if afk_col is not None:
        await afk_col.delete_one({"user_id": uid})


async def get_afk(uid):
    if uid in AFK_MEM:
        return AFK_MEM[uid]
    if afk_col is not None:
        doc = await afk_col.find_one({"user_id": uid})
        if doc:
            return {"reason": doc.get("reason", "AFK"), "time": doc.get("time")}
    return None


@yashika.on_message(filters.command("afk"))
async def afk_cmd(_, m: Message):
    reason = m.text.split(None, 1)[1] if len(m.command) > 1 else "AFK"
    await set_afk(m.from_user.id, reason)
    await m.reply_text(f"**{m.from_user.mention} is AFK**\nReason: {reason}")


@yashika.on_message(filters.incoming & filters.group, group=40)
async def afk_watcher(_, m: Message):
    if not m.from_user:
        return
    if await get_afk(m.from_user.id):
        await clear_afk(m.from_user.id)
        await m.reply_text(f"Welcome back {m.from_user.mention} 🌸")
    if m.entities:
        for ent in m.entities:
            if ent.type.name == "TEXT_MENTION" and ent.user:
                data = await get_afk(ent.user.id)
                if data:
                    await m.reply_text(
                        f"**{ent.user.first_name} is AFK**\nReason: {data.get('reason', 'AFK')}"
                    )
    if m.reply_to_message and m.reply_to_message.from_user:
        data = await get_afk(m.reply_to_message.from_user.id)
        if data:
            await m.reply_text(
                f"**{m.reply_to_message.from_user.first_name} is AFK**\n"
                f"Reason: {data.get('reason', 'AFK')}"
            )
