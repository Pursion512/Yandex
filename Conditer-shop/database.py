import sqlite3

# Название файла базы данных
DB_NAME = "shop.db"

def get_connection():
    """Функция для подключения к базе данных."""
    # check_same_thread=False нужен, чтобы мы могли обращаться к БД из разных окон PyQt
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    # Включаем поддержку внешних ключей (важно для таблицы order_items)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    """Создает таблицы, если их еще нет."""
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Таблица товаров (десертов)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            image_path TEXT
        )
    ''')

    # 2. Таблица заказов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            buyer_name TEXT NOT NULL,
            total_sum REAL NOT NULL,
            status TEXT DEFAULT 'Оплачен',
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 3. Таблица состава заказа (какие товары в каком заказе)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_id INTEGER,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products (id) ON DELETE CASCADE
        )
    ''')

    conn.commit()
    conn.close()
    print("База данных успешно инициализирована.")

def add_product(name, price, quantity, image_path):
    """Добавляет новый товар в БД (пока нужно для тестов)"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO products (name, price, quantity, image_path) VALUES (?, ?, ?, ?)",
        (name, price, quantity, image_path)
    )
    conn.commit()
    conn.close()

def get_all_products():
    """Возвращает список всех товаров из БД"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, price, quantity, image_path FROM products")
    products = cursor.fetchall()
    conn.close()
    return products

def update_product(product_id, name, price, quantity, image_path):
    """Обновляет данные существующего товара"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE products 
        SET name = ?, price = ?, quantity = ?, image_path = ?
        WHERE id = ?
    ''', (name, price, quantity, image_path, product_id))
    conn.commit()
    conn.close()

def delete_product(product_id):
    """Удаляет товар из БД"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()

def get_all_orders():
    """Возвращает список всех заказов (для продавца)"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, buyer_name, total_sum, status, order_date FROM orders ORDER BY id DESC")
    orders = cursor.fetchall()
    conn.close()
    return orders


def create_order(buyer_name, cart_data):
    """
    Создает заказ, записывает состав заказа и уменьшает количество товаров на складе.
    cart_data: словарь вида {product_id: {'name': ..., 'price': ..., 'qty': ...}}
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # 1. Считаем итоговую сумму
        total_sum = sum(item['price'] * item['qty'] for item in cart_data.values())

        # 2. Создаем запись в таблице orders
        cursor.execute(
            "INSERT INTO orders (buyer_name, total_sum, status) VALUES (?, ?, ?)",
            (buyer_name, total_sum, "Оплачен")
        )
        order_id = cursor.lastrowid  # Получаем ID только что созданного заказа

        # 3. Записываем каждый товар в order_items и обновляем склад
        for prod_id, item in cart_data.items():
            # Добавляем в состав заказа
            cursor.execute(
                "INSERT INTO order_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
                (order_id, prod_id, item['qty'])
            )
            # Вычитаем купленное количество из остатков на складе
            cursor.execute(
                "UPDATE products SET quantity = quantity - ? WHERE id = ?",
                (item['qty'], prod_id)
            )

        conn.commit()  # Сохраняем всё разом
        return True, order_id

    except Exception as e:
        conn.rollback()  # Если была ошибка, отменяем все изменения
        print(f"Ошибка при создании заказа: {e}")
        return False, str(e)
    finally:
        conn.close()

def get_order_items(order_id):
    """Возвращает список товаров в конкретном заказе"""
    conn = get_connection()
    cursor = conn.cursor()
    # Связываем таблицу состава заказа с таблицей товаров, чтобы узнать названия
    cursor.execute('''
        SELECT p.name, oi.quantity, p.price, (oi.quantity * p.price) as total
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        WHERE oi.order_id = ?
    ''', (order_id,))
    items = cursor.fetchall()
    conn.close()
    return items


if __name__ == "__main__":
    init_db()