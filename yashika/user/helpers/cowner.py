from config import OWNER_ID

def is_owner(func):
    async def wrapper(client, message):
        if message.from_user and message.from_user.id == int(OWNER_ID):
            return await func(client, message)
        await message.reply_text("Owner only.")
    return wrapper
