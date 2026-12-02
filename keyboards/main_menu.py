
# Импортируем инструменты для создания кнопок
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


# Создаём главное меню
main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="🍕 Пицца"),
            KeyboardButton(text="🍟 Снеки")
        ],
        [
            KeyboardButton(text="🥤 Напитки")
        ],
        [
            KeyboardButton(text="🛒 Моя корзина")
        ]
    ],
    resize_keyboard=True
)
