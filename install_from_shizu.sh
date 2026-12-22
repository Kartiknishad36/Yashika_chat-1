#!/bin/bash
# Build exact ShizuChat folder/file tree as Yashika (same features)
set -e
cd "$(dirname "$0")"
rm -rf _src yashika config BadAPI 2>/dev/null || true
git clone --depth 1 https://github.com/Kartiknishad36/ShizuChat_Bot.git _src
mv _src/shizuchat yashika
cp -a _src/config _src/BadAPI _src/requirements.txt _src/Dockerfile _src/Procfile _src/railway.json _src/runtime.txt _src/sample.env _src/app.json _src/heroku.yml _src/nixpacks.toml . 2>/dev/null || true
rm -rf _src
find . -type f \( -name '*.py' -o -name '*.md' -o -name '*.txt' -o -name '*.yml' -o -name '*.json' -o -name 'sample.env' \) \
  -exec sed -i 's/shizuchat/yashika/g;s/ShizuChat/Yashika/g;s/SHIZUCHAT/YASHIKA/g;s/shizuDB/yashikaDB/g;s/HEROKUBIN_01/Murda_1/g' {} +
[ -f yashika/plugin/~Chatbot.py ] && mv yashika/plugin/~Chatbot.py yashika/plugin/Chatbot.py
[ -f yashika/user/~chatbot.py ] && mv yashika/user/~chatbot.py yashika/user/chatbot.py
sed -i 's|yashika/plugin|yashika.plugin|g' yashika/modules/Clone.py 2>/dev/null || true
echo "✅ Yashika tree ready (same as Shizu). Run: python -m yashika"
