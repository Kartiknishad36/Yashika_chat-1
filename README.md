# 🌸 Yashika Chat Bot

**Own Telegram AI chatbot** — built for Yashika.

Pyrogram · MongoDB · Railway / Docker ready.

## Features
- Auto chatbot (DM + groups)
- AI commands (`/chatgpt` `/gemini` `/bard`)
- Admin tools (ban / mute / warn / tagall / zombies)
- Fun (couple, emoji, afk, games)
- Clone bot support
- Force-sub channel

## Structure
```
yashika/
  modules/     Start Ban chatbot Clone Group AI Fun …
  database/
  helpers/
  plugin/      # clone bots
  user/        # string-session userbot
  userbot/
config/
yashika_api/   # local AI stub (swap your own API)
```

## Env (Railway / .env)
| Key | Required |
|-----|----------|
| `API_ID` | ✅ |
| `API_HASH` | ✅ |
| `BOT_TOKEN` | ✅ |
| `OWNER_ID` | ✅ |
| `MONGO_URL` | ✅ |
| `DB_NAME` | optional (`yashikaDB`) |
| `UPDATE_CHNL` | optional (`Murda_1`) |
| `OWNER_USERNAME` | optional |
| `STRING_SESSION` | optional |
| `SUDOERS` | optional |

## Run
```bash
pip install -r requirements.txt
python -m yashika
```

## Deploy
Railway / Docker / Procfile included.

**Channel:** https://t.me/Murda_1  
**Repo:** https://github.com/Kartiknishad36/Yashika_chat-1
