
# Импортируем Router для создания обработчика команд
from aiogram import Router

# Импортируем Message для работы с сообщениями
from aiogram.types import Message

# Импортируем CommandStart для обработки команды /start
from aiogram.filters import CommandStart

# Импортируем главное меню с кнопками
from keyboards.main_menu import main_menu



# Создаём роутер для команд стартового меню
router = Router()



# Обрабатываем команду /start
@router.message(CommandStart())
async def start_command(message: Message):

    # Отправляем приветственный стикер
    await message.answer_sticker(
        sticker="CAACAgIAAxkBAAMJaw7izWaCoiZbJwk3rVpeI0iwzL0AAjGtAAJPeiFIODO24qRas6U9BA"
    )

    # Отправляем приветствие и главное меню
    await message.answer(
        "🍕 Добро пожаловать в нашу пиццерию! \n\n"
        "Здесь ты можешь посмотреть меню и оформить заказ.\n"
        "Рады видеть тебя у нас!\n" ,

        reply_markup=main_menu
    # показывает
    # кнопки
    # под
    # сообщением
    # бота.
    )
