import os
from dotenv import load_dotenv

# Загрузка переменных окружения из .env файла (если есть)
load_dotenv()

# Токен Telegram бота
BOT_TOKEN = os.getenv("BOT_TOKEN", "7484929871:AAEJRTtZM-olvhxY2ZArl0ewAydmwEmyo9A")

# Максимальный размер файла для отправки в Telegram (в байтах)
# Telegram ограничивает размер файла до 50 МБ
MAX_FILE_SIZE = 50 * 1024 * 1024

# Временная директория для скачанных видео
TEMP_DIR = "temp_videos"

# Настройки для YouTube
YOUTUBE_SEARCH_RESULTS = 10  # Количество результатов при поиске

# Настройки для инлайн-режима
INLINE_CACHE_TIME = 300  # Время кэширования инлайн-результатов (в секундах)
