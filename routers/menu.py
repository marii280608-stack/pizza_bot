# Импортируем необходимые библиотеки
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    FSInputFile,
    ReplyKeyboardRemove
)
from aiogram.fsm.context import FSMContext

# Импортируем функции базы данных
from database import get_pizzas, save_order

# Импортируем состояния заказа
from states.order import OrderStates

# Импортируем главное меню
from keyboards.main_menu import main_menu


# Создаём роутер
router = Router()


# Корзины пользователей
carts = {}


# Фотографии пицц
pizza_photos = {
    "Маргарита": "Images/margarita.png",
    "Пепперони": "Images/pepperoni.png",
    "Четыре сыра": "Images/four_cheese.png",
    "Гавайская": "Images/hawaiian.png"
}


# Фотографии снеков
snack_photos = {
    "Картофель фри": "Images/fries.png",
    "Наггетсы": "Images/nuggets.png",
    "Сырные палочки": "Images/cheese_sticks.png"
}


# Фотографии напитков
drink_photos = {
    "Coca-Cola": "Images/coca_cola.png",
    "Fanta": "Images/fanta.png",
    "Sprite": "Images/sprite.png",
    "Вода": "Images/water.png"
}


# Цены пицц в долларах
pizza_prices = {
    "Маргарита": [(20, 22), (25, 26), (30, 30)],
    "Пепперони": [(20, 24), (25, 28), (30, 32)],
    "Четыре сыра": [(20, 25), (25, 29), (30, 33)],
    "Гавайская": [(20, 23), (25, 27), (30, 31)]
}


# Цены снеков в долларах
snack_options = {
    "Картофель фри": [
        ("S", 21),
        ("M", 24),
        ("L", 27)
    ],
    "Наггетсы": [
        ("10 штук", 22),
        ("15 штук", 28)
    ],
    "Сырные палочки": [
        ("5 штук", 21),
        ("10 штук", 27)
    ]
}


# Цены напитков в долларах
drink_prices = {
    "Coca-Cola": 3,
    "Fanta": 3,
    "Sprite": 3,
    "Вода": 2
}


# Находим товар по ID
async def get_product(product_id):

    products = await get_pizzas()

    for product in products:

        if product[0] == product_id:
            return product

    return None


# Создаём клавиатуру с кнопками
def selection_keyboard(add_data, back_data):

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🛒 Добавить в корзину",
                    callback_data=add_data
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Назад",
                    callback_data=back_data
                )
            ]
        ]
    )


# Показываем товары категории
async def show_category(message, category):

    products = await get_pizzas()

    buttons = []

    if category == "Пицца":
        emoji = "🍕"
        prefix = "pizza"

    elif category == "Снеки":
        emoji = "🍟"
        prefix = "snack"

    else:
        emoji = "🥤"
        prefix = "drink"

    for product in products:

        product_id, name, description, price, product_category = product

        if product_category == category:

            buttons.append([
                InlineKeyboardButton(
                    text=f"{emoji} {name}",
                    callback_data=f"{prefix}_{product_id}"
                )
            ])

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=buttons
    )

    await message.answer(
        f"{emoji} Выбери товар из категории «{category}»:",
        reply_markup=keyboard
    )


# ==============================
# ПИЦЦА
# ==============================

# Показываем список пицц
@router.message(F.text == "🍕 Пицца")
async def show_pizzas(message: Message):

    await show_category(message, "Пицца")


# Выбираем пиццу
@router.callback_query(F.data.startswith("pizza_"))
async def select_pizza(callback: CallbackQuery):

    pizza_id = int(callback.data.split("_")[1])

    product = await get_product(pizza_id)

    if not product:
        await callback.answer("Пицца не найдена")
        return

    name = product[1]
    description = product[2]

    buttons = []

    for size, price in pizza_prices[name]:

        buttons.append([
            InlineKeyboardButton(
                text=f"{size} см — ${price}",
                callback_data=f"size_{pizza_id}_{size}"
            )
        ])

    buttons.append([
        InlineKeyboardButton(
            text="⬅️ Назад",
            callback_data="back_pizza"
        )
    ])

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=buttons
    )

    photo = FSInputFile(pizza_photos[name])

    await callback.message.answer_photo(
        photo=photo,
        caption=(
            f"🍕 {name}\n\n"
            f"{description}\n\n"
            "Выбери размер:"
        ),
        reply_markup=keyboard
    )

    await callback.answer()


# Выбираем размер пиццы
@router.callback_query(F.data.startswith("size_"))
async def select_size(callback: CallbackQuery):

    data = callback.data.split("_")

    pizza_id = int(data[1])
    selected_size = int(data[2])

    product = await get_product(pizza_id)

    if not product:
        await callback.answer("Пицца не найдена")
        return

    name = product[1]

    for size, price in pizza_prices[name]:

        if size == selected_size:

            keyboard = selection_keyboard(
                f"add_pizza_{pizza_id}_{size}",
                "back_pizza"
            )

            await callback.message.answer(
                f"🍕 {name}\n"
                f"Размер: {size} см\n"
                f"Цена: ${price}",
                reply_markup=keyboard
            )

            break

    await callback.answer()


# Возвращаемся к списку пицц
@router.callback_query(F.data == "back_pizza")
async def back_to_pizzas(callback: CallbackQuery):

    await show_category(callback.message, "Пицца")

    await callback.answer()


# ==============================
# СНЕKИ
# ==============================

# Показываем список снеков
@router.message(F.text == "🍟 Снеки")
async def show_snacks(message: Message):

    await show_category(message, "Снеки")


# Выбираем снек
@router.callback_query(F.data.startswith("snack_"))
async def select_snack(callback: CallbackQuery):

    snack_id = int(callback.data.split("_")[1])

    product = await get_product(snack_id)

    if not product:
        await callback.answer("Снек не найден")
        return

    name = product[1]
    description = product[2]

    buttons = []

    for index, (option, price) in enumerate(snack_options[name]):

        buttons.append([
            InlineKeyboardButton(
                text=f"{option} — ${price}",
                callback_data=f"snackoption_{snack_id}_{index}"
            )
        ])

    buttons.append([
        InlineKeyboardButton(
            text="⬅️ Назад",
            callback_data="back_snacks"
        )
    ])

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=buttons
    )

    photo = FSInputFile(snack_photos[name])

    await callback.message.answer_photo(
        photo=photo,
        caption=(
            f"🍟 {name}\n\n"
            f"{description}\n\n"
            "Выбери размер или количество:"
        ),
        reply_markup=keyboard
    )

    await callback.answer()


# Выбираем вариант снека
@router.callback_query(F.data.startswith("snackoption_"))
async def select_snack_option(callback: CallbackQuery):

    data = callback.data.split("_")

    snack_id = int(data[1])
    option_index = int(data[2])

    product = await get_product(snack_id)

    if not product:
        await callback.answer("Снек не найден")
        return

    name = product[1]

    option, price = snack_options[name][option_index]

    keyboard = selection_keyboard(
        f"add_snack_{snack_id}_{option_index}",
        "back_snacks"
    )

    await callback.message.answer(
        f"🍟 {name}\n"
        f"Выбрано: {option}\n"
        f"Цена: ${price}",
        reply_markup=keyboard
    )

    await callback.answer()


# Возвращаемся к списку снеков
@router.callback_query(F.data == "back_snacks")
async def back_to_snacks(callback: CallbackQuery):

    await show_category(callback.message, "Снеки")

    await callback.answer()


# ==============================
# НАПИТКИ
# ==============================

# Показываем список напитков
@router.message(F.text == "🥤 Напитки")
async def show_drinks(message: Message):

    await show_category(message, "Напитки")


# Выбираем напиток
@router.callback_query(F.data.startswith("drink_"))
async def select_drink(callback: CallbackQuery):

    drink_id = int(callback.data.split("_")[1])

    product = await get_product(drink_id)

    if not product:
        await callback.answer("Напиток не найден")
        return

    name = product[1]
    description = product[2]

    price = drink_prices[name]

    keyboard = selection_keyboard(
        f"add_drink_{drink_id}",
        "back_drinks"
    )

    photo = FSInputFile(drink_photos[name])

    await callback.message.answer_photo(
        photo=photo,
        caption=(
            f"🥤 {name}\n\n"
            f"{description}\n\n"
            f"Цена: ${price}"
        ),
        reply_markup=keyboard
    )

    await callback.answer()


# Возвращаемся к списку напитков
@router.callback_query(F.data == "back_drinks")
async def back_to_drinks(callback: CallbackQuery):

    await show_category(callback.message, "Напитки")

    await callback.answer()


# ==============================
# ДОБАВЛЕНИЕ В КОРЗИНУ
# ==============================

@router.callback_query(F.data.startswith("add_"))
async def add_to_cart(callback: CallbackQuery):

    data = callback.data.split("_")

    category = data[1]
    product_id = int(data[2])

    product = await get_product(product_id)

    if not product:
        await callback.answer("Товар не найден")
        return

    name = product[1]

    # Определяем цену и вариант товара
    if category == "pizza":

        size = int(data[3])

        for product_size, price in pizza_prices[name]:

            if product_size == size:
                option = f"{size} см"
                break

    elif category == "snack":

        option_index = int(data[3])

        option, price = snack_options[name][option_index]

    else:

        option = "Обычный"
        price = drink_prices[name]

    # Получаем корзину пользователя
    user_id = callback.from_user.id

    if user_id not in carts:
        carts[user_id] = []

    # Проверяем, есть ли такой товар в корзине
    found = False

    for item in carts[user_id]:

        if item["name"] == name and item["option"] == option:

            item["quantity"] += 1
            found = True
            break

    # Если товара ещё нет, добавляем его
    if not found:

        carts[user_id].append({
            "name": name,
            "option": option,
            "price": price,
            "quantity": 1
        })

    await callback.answer(
        f"✅ {name} добавлен в корзину!",
        show_alert=True
    )


# ==============================
# КОРЗИНА
# ==============================

# Формируем текст корзины
def get_cart_text(user_cart):

    text = "🛒 ТВОЯ КОРЗИНА\n\n"

    total = 0

    for item in user_cart:

        name = item["name"]
        option = item["option"]
        price = item["price"]
        quantity = item["quantity"]

        item_total = price * quantity

        total += item_total

        text += (
            f"🍽 {name}\n"
            f"Вариант: {option}\n"
            f"Количество: {quantity}\n"
            f"Цена: ${price}\n"
            f"Сумма: ${item_total}\n\n"
        )

    text += "──────────────\n"
    text += f"💰 ИТОГО: ${total}"

    return text, total


# Показываем корзину
@router.message(F.text == "🛒 Моя корзина")
async def show_cart(message: Message):

    user_id = message.from_user.id

    user_cart = carts.get(user_id, [])

    if not user_cart:

        await message.answer(
            "🛒 Твоя корзина пока пустая!"
        )
        return

    text, total = get_cart_text(user_cart)

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Оформить заказ",
                    callback_data="checkout"
                )
            ]
        ]
    )

    await message.answer(
        text,
        reply_markup=keyboard
    )


# ==============================
# ОФОРМЛЕНИЕ ЗАКАЗА
# ==============================

# Начинаем оформление заказа
@router.callback_query(F.data == "checkout")
async def checkout(callback: CallbackQuery, state: FSMContext):

    user_id = callback.from_user.id

    user_cart = carts.get(user_id, [])

    if not user_cart:
        await callback.answer(
            "Корзина пустая!",
            show_alert=True
        )
        return

    # Переходим к состоянию ожидания имени
    await state.set_state(OrderStates.waiting_for_name)

    await callback.message.answer(
        "📝 Давай оформим заказ!\n\n"
        "Как тебя зовут?"
    )

    await callback.answer()


# Получаем имя клиента
@router.message(OrderStates.waiting_for_name)
async def get_customer_name(message: Message, state: FSMContext):

    customer_name = message.text.strip() if message.text else ""

    if len(customer_name) < 2:
        await message.answer(
            "Пожалуйста, введи имя ещё раз."
        )
        return

    # Сохраняем имя
    await state.update_data(
        customer_name=customer_name
    )

    # Переходим к запросу телефона
    await state.set_state(OrderStates.waiting_for_phone)

    await message.answer(
        "📱 Теперь введи номер телефона для доставки.",
        reply_markup=ReplyKeyboardRemove()
    )


# Получаем номер телефона
@router.message(OrderStates.waiting_for_phone)
async def get_customer_phone(message: Message, state: FSMContext):

    phone = message.text.strip() if message.text else ""

    if len(phone) < 5:
        await message.answer(
            "Номер выглядит слишком коротким. Попробуй ещё раз."
        )
        return

    # Сохраняем телефон
    await state.update_data(
        phone=phone
    )

    # Переходим к запросу адреса
    await state.set_state(OrderStates.waiting_for_address)

    await message.answer(
        "🏠 Напиши адрес доставки."
    )


# Получаем адрес доставки
@router.message(OrderStates.waiting_for_address)
async def get_customer_address(message: Message, state: FSMContext):

    address = message.text.strip() if message.text else ""

    if len(address) < 5:
        await message.answer(
            "Пожалуйста, введи полный адрес доставки."
        )
        return

    # Получаем сохранённые данные
    data = await state.get_data()

    customer_name = data["customer_name"]
    phone = data["phone"]

    # Получаем корзину
    user_id = message.from_user.id
    user_cart = carts.get(user_id, [])

    if not user_cart:
        await state.clear()
        await message.answer(
            "Корзина оказалась пустой. Добавь товары заново."
        )
        return

    # Формируем список товаров для базы данных
    items_text = ""

    for item in user_cart:

        item_total = item["price"] * item["quantity"]

        items_text += (
            f"{item['name']} "
            f"({item['option']}) x{item['quantity']} "
            f"= ${item_total}\n"
        )

    # Считаем общую стоимость
    total = sum(
        item["price"] * item["quantity"]
        for item in user_cart
    )

    # Сохраняем адрес и данные заказа
    await state.update_data(
        address=address,
        items=items_text,
        total=total
    )

    # Переходим к подтверждению
    await state.set_state(
        OrderStates.waiting_for_confirmation
    )

    # Показываем итог заказа
    confirmation_text = (
        "📋 ПРОВЕРЬ СВОЙ ЗАКАЗ\n\n"
        f"👤 Имя: {customer_name}\n"
        f"📱 Телефон: {phone}\n"
        f"🏠 Адрес: {address}\n\n"
        "🍕 Товары:\n"
        f"{items_text}\n"
        "──────────────\n"
        f"💰 ИТОГО: ${total}\n\n"
        "Всё правильно?"
    )

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Подтвердить заказ",
                    callback_data="confirm_order"
                )
            ],
            [
                InlineKeyboardButton(
                    text="❌ Отменить",
                    callback_data="cancel_order"
                )
            ]
        ]
    )

    await message.answer(
        confirmation_text,
        reply_markup=keyboard
    )


# Подтверждаем и сохраняем заказ
@router.callback_query(
    OrderStates.waiting_for_confirmation,
    F.data == "confirm_order"
)
async def confirm_order(callback: CallbackQuery, state: FSMContext):

    # Получаем данные заказа
    data = await state.get_data()

    user_id = callback.from_user.id

    # Сохраняем заказ в базу данных
    await save_order(
        user_id=user_id,
        customer_name=data["customer_name"],
        phone=data["phone"],
        address=data["address"],
        items=data["items"],
        total=data["total"]
    )

    # Очищаем корзину
    carts.pop(user_id, None)

    # Очищаем состояние
    await state.clear()

    await callback.message.answer(
        "🎉 ТВОЙ ЗАКАЗ ПРИНЯТ!\n\n"
        f"💰 Сумма заказа: ${data['total']}\n\n"
        "Спасибо за заказ! ❤️",
        reply_markup=main_menu
    )

    await callback.answer("Заказ сохранён!")


# Отменяем оформление заказа
@router.callback_query(
    OrderStates.waiting_for_confirmation,
    F.data == "cancel_order"
)
async def cancel_order(callback: CallbackQuery, state: FSMContext):

    # Очищаем состояние, но оставляем товары в корзине
    await state.clear()

    await callback.message.answer(
        "❌ Оформление заказа отменено.\n"
        "Товары остались в твоей корзине.",
        reply_markup=main_menu
    )

    await callback.answer()


# Команда для отмены оформления заказа
@router.message(Command("cancel"))
async def cancel_process(message: Message, state: FSMContext):

    # Проверяем, есть ли активное состояние
    current_state = await state.get_state()

    if current_state is None:
        await message.answer(
            "Сейчас нечего отменять."
        )
        return

    # Очищаем состояние
    await state.clear()

    await message.answer(
        "Оформление заказа отменено.",
        reply_markup=main_menu
    )

