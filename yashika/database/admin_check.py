from pyrogram.types import Message
from pyrogram.enums import ChatMemberStatus

async def admin_check(message: Message) -> bool:
    if not message.from_user:
        return False
    user_id = message.from_user.id
    try:
        member = await message.chat.get_member(user_id)
        return member.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)
    except Exception:
        return False
