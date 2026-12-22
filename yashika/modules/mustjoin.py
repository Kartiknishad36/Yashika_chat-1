"""Force-subscribe channel — soft fail, never breaks bot."""
from pyrogram import filters
from pyrogram.errors import (
    ChatAdminRequired,
    UserNotParticipant,
    ChatWriteForbidden,
    ChannelInvalid,
    PeerIdInvalid,
)
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

from config import OWNER_ID, SUDOERS, UPDATE_CHNL
from yashika import yashika

MUST_JOIN = (
    (UPDATE_CHNL or "Murda_1")
    .replace("https://t.me/", "")
    .replace("http://t.me/", "")
    .strip("@/ ")
    or "Murda_1"
)
LINK = f"https://t.me/{MUST_JOIN}"

ALLOWED = set()
try:
    ALLOWED.add(int(OWNER_ID))
except Exception:
    pass
for x in SUDOERS or []:
    try:
        ALLOWED.add(int(x))
    except Exception:
        pass


@yashika.on_message(filters.incoming & filters.private, group=-1)
async def must_join(_, m: Message):
    if not MUST_JOIN or not m.from_user:
        return
    if m.from_user.id in ALLOWED:
        return
    try:
        await yashika.get_chat_member(MUST_JOIN, m.from_user.id)
        return
    except UserNotParticipant:
        try:
            await m.reply_photo(
                photo="https://files.catbox.moe/6px3gg.jpg",
                caption=(
                    f"**👋 Hello {m.from_user.mention}**\n\n"
                    f"Join channel to use Yashika:\n{LINK}"
                ),
                reply_markup=InlineKeyboardMarkup(
                    [[InlineKeyboardButton("๏ Join Channel ๏", url=LINK)]]
                ),
            )
            await m.stop_propagation()
        except ChatWriteForbidden:
            pass
        except Exception:
            pass
    except (ChatAdminRequired, ChannelInvalid, PeerIdInvalid) as e:
        print(f"Mustjoin soft-skip: {e}")
    except Exception as e:
        print(f"Mustjoin soft-fail: {e}")
