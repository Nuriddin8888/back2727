import sqlite3

from config import SUPER_ADMIN

db = sqlite3.connect("database.db", check_same_thread=False)
cursor = db.cursor()



async def db_start():
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT,
        tg_id INTEGER UNIQUE,
        phone_number TEXT,
        is_admin BOOLEAN DEFAULT FALSE)
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        img TEXT)
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        img TEXT,
        category_id INTEGER,
        price INTEGER,
        description TEXT,
        FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE)
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cart(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            product_id INTEGER,
            qty INTEGER DEFAULT 1,
            UNIQUE(user_id, product_id)
        )
""")

    db.commit()


async def get_all_user():
    cursor.execute("SELECT tg_id FROM users")
    return cursor.fetchall()

async def check_user(tg_id):
    cursor.execute("SELECT * FROM users WHERE tg_id = ?", (tg_id,))
    return cursor.fetchone()


async def create_user(first_name, tg_id, phone_number):
    is_admin = True if tg_id == SUPER_ADMIN else False
    cursor.execute("INSERT OR IGNORE INTO users (first_name, tg_id, phone_number, is_admin) VALUES (?, ?, ?, ?)",
                   (first_name, tg_id, phone_number, is_admin))
    db.commit()


async def add_admin_user(tg_id):
    cursor.execute("UPDATE users SET is_admin = True WHERE tg_id = ?", (tg_id,))
    db.commit()


async def remove_admin_user(tg_id):
    cursor.execute("UPDATE users SET is_admin = False WHERE tg_id = ?", (tg_id,))
    db.commit()


async def get_user_by_tg_id(tg_id):
    cursor.execute("SELECT * FROM users WHERE tg_id = ?", (tg_id,))
    return cursor.fetchone()


async def categories_list():
    cursor.execute("SELECT * FROM categories")
    return cursor.fetchall()


async def create_category(name, img):
    cursor.execute("INSERT INTO categories (name, img) VALUES (?, ?)", (name, img))
    db.commit()


async def delete_category(cat_id):
    cursor.execute("DELETE FROM categories WHERE id = ?", (cat_id,))
    db.commit()


async def get_category(cat_id):
    cursor.execute("SELECT * FROM categories WHERE id = ?", (cat_id,))
    return cursor.fetchone()


async def products_list():
    cursor.execute("SELECT * FROM products")
    return cursor.fetchall()


async def create_product(name, img, category_id, price, description):
    cursor.execute(
        "INSERT INTO products (name, img, category_id, price, description) VALUES (?, ?, ?, ?, ?)",
        (name, img, category_id, price, description))
    db.commit()


async def get_products(cat_id):
    cursor.execute("SELECT * FROM products WHERE category_id = ?", (cat_id,))
    return cursor.fetchall()


async def get_product(prod_id):
    cursor.execute("SELECT * FROM products WHERE id = ?", (prod_id,))
    return cursor.fetchone()


def add_to_cart(user_id, product_id):
    cursor.execute("""
        INSERT INTO cart(user_id, product_id, qty)
        VALUES (?, ?, 1)
        ON CONFLICT(user_id, product_id)
        DO UPDATE SET qty = qty + 1
    """, (user_id, product_id))
    db.commit()


def get_cart_qty(user_id, product_id):
    cursor.execute("SELECT qty FROM cart WHERE user_id = ? AND product_id = ?", (user_id, product_id))
    result = cursor.fetchone()
    return result[0] if result else 0


def get_user_cart(user_id):
    cursor.execute("""
        SELECT products.name, products.price, cart.qty
        FROM cart
        JOIN products ON products.id = cart.product_id
        WHERE cart.user_id = ?
    """, (user_id,))
    
    return cursor.fetchall()


def clear_cart(user_id):
    cursor.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
    db.commit()


def cart_plus(user_id, product_id):
    cursor.execute("UPDATE cart SET qty = qty + 1 WHERE user_id = ? AND product_id = ?", (user_id, product_id))
    db.commit()


def cart_minus(user_id, product_id):
    cursor.execute(
        "SELECT qty FROM cart WHERE user_id = ? AND product_id = ?",
        (user_id, product_id)
    )

    result = cursor.fetchone()

    if result and result[0] > 1:
        cursor.execute(
            "UPDATE cart SET qty = qty - 1 WHERE user_id = ? AND product_id = ?",
            (user_id, product_id)
        )
        db.commit()



def cart_delete(user_id, product_id):
    cursor.execute("DELETE FROM cart WHERE user_id = ? AND product_id = ?", (user_id, product_id))
    db.commit()
    