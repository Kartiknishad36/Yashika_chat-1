# 🌸 Yashika Chat Bot

**Advanced Telegram AI Chatbot** — pure **Pyrogram**, Railway / Render / Docker ready.

## Features
- Auto chat (DM + Groups) with learn mode
- Multi language (`/lang`)
- Group admin tools (ban / mute / purge / pin)
- Owner broadcast
- Fun: couple, joke, quote, shayari
- AFK system
- Stats / ping / id / info
- Force-subscribe (soft — never crashes bot)

## Env vars
`API_ID` `API_HASH` `BOT_TOKEN` `OWNER_ID` `MONGO_URL`  
Optional: `DB_NAME` `UPDATE_CHNL` `SUPPORT_GRP` `OWNER_USERNAME` `SUDOERS` `LOG_GROUP_ID`

## Deploy
Railway: connect repo → set env → deploy  
Docker: `docker build -t yashika . && docker run --env-file .env -p 8000:8000 yashika`  
Local: `pip install -r requirements.txt && python -m yashika`

Default channel: https://t.me/Murda_1
