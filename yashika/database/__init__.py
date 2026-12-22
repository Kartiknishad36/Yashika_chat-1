from yashika import db

users_col = db.users if db is not None else None
chats_col = db.chats if db is not None else None
status_col = db.chatbot_status if db is not None else None
lang_col = db.chat_lang if db is not None else None
afk_col = db.afk if db is not None else None
