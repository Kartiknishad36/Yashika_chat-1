# 🌸 Yashika Chat Bot

**Same folders, same files, same features as ShizuChat** — branded as **Yashika**.

## Full tree (mirrors ShizuChat)

```
yashika/
  __init__.py / __main__.py
  modules/     Afk Ban Bard Bgremove Block Callback Chatgpt Clone
               Commands Couples Cradit Editmsg Emoji Eval Gemini Genlink
               Group Id_chatbot Mustjoin Restart Start Telegraph chatbot ...
  modules/helpers/
  database/    (all Shizu DB helpers)
  plugin/      (clone bot plugins + Chatbot)
  user/        (id-chatbot)
  userbot/
config/
BadAPI/
```

## Deploy (Railway / Docker)

Dockerfile **auto-builds** the full tree from ShizuChat source and renames to Yashika on every deploy.

### Env vars
| Key | Required |
|-----|----------|
| API_ID | ✅ |
| API_HASH | ✅ |
| BOT_TOKEN | ✅ |
| OWNER_ID | ✅ |
| MONGO_URL | ✅ |
| UPDATE_CHNL | optional (`Murda_1`) |
| STRING_SESSION | optional (id-chatbot) |

### Local full tree
```bash
bash install_from_shizu.sh
pip install -r requirements.txt
python -m yashika
```

Force-sub channel: https://t.me/Murda_1

Repo: https://github.com/Kartiknishad36/Yashika_chat-1
