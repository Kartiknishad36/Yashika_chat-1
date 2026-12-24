"""Clone bot Start/Help/Ping handlers (plugin package)."""
from pyrogram import filters
from pyrogram.types import Message

# These handlers bind to whatever Client loads plugins=root="yashika.plugin"
# Main bot uses yashika.modules.Start — this is for cloned bots.


def register(app):
    @app.on_message(filters.command(["start"]))
    async def clone_start(_, m: Message):
        await m.reply_text(
            f"**Hey {m.from_user.mention if m.from_user else 'User'}**\n"
            f"Clone bot is online.\n/help · /ping · /chatbot"
        )

    @app.on_message(filters.command(["help"]))
    async def clone_help(_, m: Message):
        await m.reply_text("**Help**\n/start /ping /chatbot /lang /id")

    @app.on_message(filters.command(["ping"]))
    async def clone_ping(_, m: Message):
        await m.reply_text("**Pong!** ✅")
