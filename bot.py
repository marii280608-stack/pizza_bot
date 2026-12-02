
# Импортируем класс Bot для создания Telegram-бота
from aiogram import Bot

# Импортируем Dispatcher для обработки сообщений
from aiogram import Dispatcher

# Импортируем токен из файла config.py
from config import BOT_TOKEN

# Импортируем наш роутер с командой /start
from routers.start import router

# Импортируем функцию создания базы данных
from database import create_db

# Импортируем роутер меню
from routers.menu import router as menu_router


# Создаём объект бота с нашим токеном
bot = Bot(token=BOT_TOKEN)

# Создаём диспетчер для управления обработчиками
dp = Dispatcher()



# Главная асинхронная функция
async def main():


    # Подключаем роутер меню
    dp.include_router(menu_router)

    # Создаём базу данных и таблицу с пиццами
    await create_db()

    # Подключаем роутер к диспетчеру
    dp.include_router(router)

    # Запускаем бота и начинаем получать сообщения
    await dp.start_polling(bot)



# Проверяем, что файл запущен напрямую
if __name__ == "__main__":
    # Запускаем главную функцию
    import asyncio
    asyncio.run(main())
