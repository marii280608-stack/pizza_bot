
# Импортируем классы для создания состояний
from aiogram.fsm.state import State, StatesGroup


# Создаём состояния оформления заказа
class OrderStates(StatesGroup):

    # Ожидаем имя клиента
    waiting_for_name = State()

    # Ожидаем номер телефона
    waiting_for_phone = State()

    # Ожидаем адрес доставки
    waiting_for_address = State()

    # Ожидаем подтверждение заказа
    waiting_for_confirmation = State()
