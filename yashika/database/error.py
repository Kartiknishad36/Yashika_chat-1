import traceback
from functools import wraps
from yashika import LOGGER

def capture_err(func):
    @wraps(func)
    async def capture(client, message, *args, **kwargs):
        try:
            return await func(client, message, *args, **kwargs)
        except Exception as err:
            LOGGER.error(traceback.format_exc())
            try:
                await message.reply(f"Error: `{err}`")
            except Exception:
                pass
            raise err
    return capture
