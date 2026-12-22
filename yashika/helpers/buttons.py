from pyrogram.types import InlineKeyboardButton


def start_buttons(username: str):
    return [
        [InlineKeyboardButton("➕ Add to Group", url=f"https://t.me/{username}?startgroup=true")],
        [
            InlineKeyboardButton("📖 Help", callback_data="help_main"),
            InlineKeyboardButton("💬 Support", url="https://t.me/Murda_1"),
        ],
        [InlineKeyboardButton("📢 Updates", url="https://t.me/Murda_1")],
    ]


HELP_BTNS = [
    [
        InlineKeyboardButton("🤖 Chatbot", callback_data="help_chat"),
        InlineKeyboardButton("🛠 Tools", callback_data="help_tools"),
    ],
    [
        InlineKeyboardButton("👮 Admin", callback_data="help_admin"),
        InlineKeyboardButton("🎮 Fun", callback_data="help_fun"),
    ],
    [InlineKeyboardButton("🔙 Close", callback_data="close")],
]

CHATBOT_ON = [
    [
        InlineKeyboardButton("✅ Enable", callback_data="enable_chatbot"),
        InlineKeyboardButton("❌ Disable", callback_data="disable_chatbot"),
    ],
    [InlineKeyboardButton("🔙 Close", callback_data="close")],
]
