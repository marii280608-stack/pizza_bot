
# Импортируем модуль os для работы с переменными окружения
import os

# Импортируем функцию для загрузки данных из файла .env
from dotenv import load_dotenv

# Загружаем переменные из файла .env
load_dotenv()

# Получаем токен нашего Telegram-бота
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Проверяем, указан ли токен
if not BOT_TOKEN:
    raise ValueError("Не найден токен бота! Проверь файл .env")
