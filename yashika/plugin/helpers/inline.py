from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

CHATBOT_ON = InlineKeyboardMarkup([
    [InlineKeyboardButton("Enable", callback_data="enable_chatbot"),
     InlineKeyboardButton("Disable", callback_data="disable_chatbot")],
])

CLOSE = InlineKeyboardMarkup([[InlineKeyboardButton("✘ Close", callback_data="close")]])
