from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
from pyrogram.errors import (
    ChatAdminRequired, UserNotParticipant, ChatWriteForbidden,
    ChannelInvalid, PeerIdInvalid,
)
from yashika import yashika as app
from config import UPDATE_CHNL, OWNER_ID, SUDOERS

MUST_JOIN = (UPDATE_CHNL or "Murda_1").replace("https://t.me/", "").replace("http://t.me/", "").strip("@/ ") or "Murda_1"
MUST_JOIN_LINK = f"https://t.me/{MUST_JOIN}"
_ALLOWED = set()
try:
    _ALLOWED.add(int(OWNER_ID))
except Exception:
    pass
for x in (SUDOERS or []):
    try:
        _ALLOWED.add(int(x))
    except Exception:
        pass

@app.on_message(filters.incoming & filters.private, group=-1)
async def must_join_channel(app: Client, msg: Message):
    if not MUST_JOIN or not msg.from_user:
        return
    if msg.from_user.id in _ALLOWED:
        return
    try:
        await app.get_chat_member(MUST_JOIN, msg.from_user.id)
        return
    except UserNotParticipant:
        try:
            await msg.reply_photo(
                photo="https://envs.sh/Tn_.jpg",
                caption=(
                    f"**👋 ʜᴇʟʟᴏ {msg.from_user.mention},**\n\n"
                    f"**ʏᴏᴜ ɴᴇᴇᴅ ᴛᴏ ᴊᴏɪɴ ᴛʜᴇ [ᴄʜᴀɴɴᴇʟ]({MUST_JOIN_LINK}) "
                    f"ᴛᴏ sᴇɴᴅ ᴍᴇssᴀɢᴇs ɪɴ ᴛʜɪs ʙᴏᴛ.**"
                ),
                reply_markup=InlineKeyboardMarkup(
                    [[InlineKeyboardButton("๏ ᴊᴏɪɴ ᴄʜᴀɴɴᴇʟ ๏", url=MUST_JOIN_LINK)]]
                ),
            )
            await msg.stop_propagation()
        except Exception:
            pass
    except (ChatAdminRequired, ChannelInvalid, PeerIdInvalid) as e:
        print(f"Mustjoin skipped: {e}")
    except Exception as e:
        print(f"Mustjoin soft-fail: {e}")
