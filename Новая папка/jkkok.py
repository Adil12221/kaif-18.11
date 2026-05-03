import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("8009782354:AAHQ0YckUogaANeaeItVU-l32YS3GunsNas")  # ключ бота, который вы получили от BotFather
DATABASE_URL = os.getenv("DATABASE_URL")  # URL вашей базы данных

# Дополнительные настройки
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")  # уровень логирования
COMMAND_PREFIX = os.getenv("COMMAND_PREFIX", "!")  # префикс для команд
