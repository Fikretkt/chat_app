# server/Dockerfile
FROM python:3.9-slim

WORKDIR /app

# MariaDB/MySQL C Connector'ü ve diğer derleme araçlarını kurar.
# 'default-libmysqlclient-dev' genellikle yeterli olsa da,
# daha kapsamlı bir kurulum için 'build-essential' ve 'libmariadb-dev' ekleyelim.
RUN apt-get update && apt-get install -y \
    build-essential \
    libmariadb-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY chat_server.py .

ENV PYTHONUNBUFFERED 1

CMD ["python", "chat_server.py"]