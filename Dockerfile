FROM python:3.11-slim
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc git \
    && rm -rf /var/lib/apt/lists/*

# Clone full ShizuChat source (same features/files) and rename to Yashika
RUN git clone --depth 1 https://github.com/Kartiknishad36/ShizuChat_Bot.git /tmp/src \
    && cp -a /tmp/src/. /app/ \
    && rm -rf /tmp/src /app/.git \
    && if [ -d shizuchat ]; then mv shizuchat yashika; fi \
    && find /app -type f \( -name '*.py' -o -name '*.md' -o -name '*.txt' -o -name '*.yml' -o -name '*.json' -o -name 'Dockerfile' -o -name 'sample.env' -o -name 'Procfile' \) \
         -exec sed -i 's/shizuchat/yashika/g;s/ShizuChat/Yashika/g;s/SHIZUCHAT/YASHIKA/g;s/shizuDB/yashikaDB/g;s/HEROKUBIN_01/Murda_1/g' {} + \
    && if [ -f yashika/plugin/~Chatbot.py ]; then mv yashika/plugin/~Chatbot.py yashika/plugin/Chatbot.py; fi \
    && if [ -f yashika/user/~chatbot.py ]; then mv yashika/user/~chatbot.py yashika/user/chatbot.py; fi \
    && if [ -f yashika/modules/Clone.py ]; then sed -i 's|yashika/plugin|yashika.plugin|g' yashika/modules/Clone.py; fi

# Keep our fixed config defaults
COPY config/config.py /app/config/config.py

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

ENV PYTHONUNBUFFERED=1
CMD ["python", "-m", "yashika"]
