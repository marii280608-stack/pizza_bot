
# Импортируем библиотеку для работы с базой данных
import aiosqlite


# Название файла базы данных
DATABASE_NAME = "pizza.db"


# Функция для создания базы данных
async def create_db():

    # Подключаемся к базе данных
    async with aiosqlite.connect(DATABASE_NAME) as db:

        # Создаём таблицу товаров
        await db.execute("""
            CREATE TABLE IF NOT EXISTS pizzas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                price INTEGER NOT NULL,
                category TEXT NOT NULL DEFAULT 'Пицца'
            )
        """)

        # Проверяем столбцы таблицы
        async with db.execute("PRAGMA table_info(pizzas)") as cursor:
            columns = await cursor.fetchall()

        column_names = [column[1] for column in columns]

        # Добавляем категорию, если её ещё нет
        if "category" not in column_names:
            await db.execute("""
                ALTER TABLE pizzas
                ADD COLUMN category TEXT NOT NULL DEFAULT 'Пицца'
            """)

        # Список пицц
        pizzas = [
            ("Маргарита", "Сыр, томаты и соус", 45000, "Пицца"),
            ("Пепперони", "Колбаса пепперони и сыр", 55000, "Пицца"),
            ("Четыре сыра", "Моцарелла, пармезан и другие сыры", 60000, "Пицца"),
            ("Гавайская", "Курица, ананасы и сыр", 52000, "Пицца")
        ]

        # Добавляем пиццы в базу
        for pizza in pizzas:
            await db.execute("""
                INSERT INTO pizzas (name, description, price, category)
                SELECT ?, ?, ?, ?
                WHERE NOT EXISTS (
                    SELECT 1 FROM pizzas
                    WHERE name = ? AND category = ?
                )
            """, (*pizza, pizza[0], pizza[3]))

        # Список снеков
        snacks = [
            ("Картофель фри", "Хрустящий картофель", 20000, "Снеки"),
            ("Наггетсы", "Куриные наггетсы", 25000, "Снеки"),
            ("Сырные палочки", "Палочки с сыром", 30000, "Снеки")
        ]

        # Добавляем снеки в базу
        for snack in snacks:
            await db.execute("""
                INSERT INTO pizzas (name, description, price, category)
                SELECT ?, ?, ?, ?
                WHERE NOT EXISTS (
                    SELECT 1 FROM pizzas
                    WHERE name = ? AND category = ?
                )
            """, (*snack, snack[0], snack[3]))

        # Список напитков
        drinks = [
            ("Coca-Cola", "Газированный напиток", 12000, "Напитки"),
            ("Fanta", "Апельсиновый напиток", 12000, "Напитки"),
            ("Sprite", "Лимонно-лаймовый напиток", 12000, "Напитки"),
            ("Вода", "Питьевая вода", 7000, "Напитки")
        ]

        # Добавляем напитки в базу
        for drink in drinks:
            await db.execute("""
                INSERT INTO pizzas (name, description, price, category)
                SELECT ?, ?, ?, ?
                WHERE NOT EXISTS (
                    SELECT 1 FROM pizzas
                    WHERE name = ? AND category = ?
                )
            """, (*drink, drink[0], drink[3]))

        # Создаём таблицу размеров пицц
        await db.execute("""
            CREATE TABLE IF NOT EXISTS pizza_sizes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pizza_id INTEGER NOT NULL,
                size INTEGER NOT NULL,
                price REAL NOT NULL,
                UNIQUE(pizza_id, size)
            )
        """)

        # Размеры и цены пицц в долларах
        pizza_prices = {
            "Маргарита": [(20, 22), (25, 26), (30, 30)],
            "Пепперони": [(20, 24), (25, 28), (30, 32)],
            "Четыре сыра": [(20, 25), (25, 29), (30, 33)],
            "Гавайская": [(20, 23), (25, 27), (30, 31)]
        }

        # Сохраняем размеры и цены пицц
        for pizza_name, sizes in pizza_prices.items():

            # Находим ID пиццы
            async with db.execute(
                "SELECT id FROM pizzas WHERE name = ? AND category = 'Пицца'",
                (pizza_name,)
            ) as cursor:
                pizza = await cursor.fetchone()

            if pizza:
                pizza_id = pizza[0]

                # Добавляем размеры
                for size, price in sizes:
                    await db.execute("""
                        INSERT OR IGNORE INTO pizza_sizes
                        (pizza_id, size, price)
                        VALUES (?, ?, ?)
                    """, (pizza_id, size, price))

        # Создаём таблицу заказов
        await db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                customer_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                address TEXT NOT NULL,
                items TEXT NOT NULL,
                total REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Сохраняем все изменения
        await db.commit()


# Функция для получения всех товаров
async def get_pizzas():

    async with aiosqlite.connect(DATABASE_NAME) as db:

        async with db.execute("""
            SELECT id, name, description, price, category
            FROM pizzas
        """) as cursor:

            products = await cursor.fetchall()

            return products


# Функция для получения размеров конкретной пиццы
async def get_pizza_sizes(pizza_name):

    async with aiosqlite.connect(DATABASE_NAME) as db:

        async with db.execute("""
            SELECT pizza_sizes.size, pizza_sizes.price
            FROM pizza_sizes
            JOIN pizzas ON pizzas.id = pizza_sizes.pizza_id
            WHERE pizzas.name = ?
            ORDER BY pizza_sizes.size
        """, (pizza_name,)) as cursor:

            sizes = await cursor.fetchall()

            return sizes


# Функция для сохранения заказа
async def save_order(
    user_id,
    customer_name,
    phone,
    address,
    items,
    total
):

    async with aiosqlite.connect(DATABASE_NAME) as db:

        await db.execute("""
            INSERT INTO orders (
                user_id,
                customer_name,
                phone,
                address,
                items,
                total
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            customer_name,
            phone,
            address,
            items,
            total
        ))

        # Сохраняем заказ
        await db.commit()
