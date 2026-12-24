from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

CLOSE_BTN = [[InlineKeyboardButton("✘ Close", callback_data="close")]]

CHATBOT_ON = InlineKeyboardMarkup([
    [InlineKeyboardButton("Enable", callback_data="enable_chatbot"),
     InlineKeyboardButton("Disable", callback_data="disable_chatbot")],
])

HELP_BTN = InlineKeyboardMarkup([
    [InlineKeyboardButton("Chat", callback_data="help_chat"),
     InlineKeyboardButton("Tools", callback_data="help_tools")],
    [InlineKeyboardButton("Admin", callback_data="help_admin"),
     InlineKeyboardButton("Fun", callback_data="help_fun")],
    [InlineKeyboardButton("✘ Close", callback_data="close")],
])

DEV_OP = InlineKeyboardMarkup([
    [InlineKeyboardButton("📢 Channel", url="https://t.me/Murda_1")],
    [InlineKeyboardButton("✘ Close", callback_data="close")],
])

def language_buttons(languages: dict):
    buttons, row = [], []
    for lang, code in languages.items():
        row.append(InlineKeyboardButton(lang.capitalize(), callback_data=f"setlang_{code}"))
        if len(row) == 3:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("✘ Close", callback_data="close")])
    return InlineKeyboardMarkup(buttons)
