from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
import app.db_setup as db


phone_num = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text='Telefon raqamni ulashish', request_contact=True)]],
    resize_keyboard=True,
    one_time_keyboard=True
)


pre_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="Mening ma'lumotlarim"), 
            KeyboardButton(text='Menu')
        ],
        [
            KeyboardButton(text="Savatcha 🛒")
        ]
    ],
    resize_keyboard=True
)


pre_menu_for_admin = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Mening ma'lumotlarim"), KeyboardButton(text='Menu')],
        [KeyboardButton(text="Botni boshqarish")],
        [
            KeyboardButton(text="Savatcha 🛒")
        ]
    ],
    resize_keyboard=True
)


admin_panel = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Admin qo'shish"), KeyboardButton(text="Admin o'chirish")],
        [KeyboardButton(text="Kategoriyalar"), KeyboardButton(text="Mahsulotlar")],
        [KeyboardButton(text="Orqaga"), KeyboardButton(text="Reklama Qo'shish")] 
    ],
    resize_keyboard=True
)


orqaga = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text='Orqaga')]],
    resize_keyboard=True
)


set_categories = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Kategoriyalar ro'yhati"), KeyboardButton(text="Kategoriya qo'shish")],
        [KeyboardButton(text="Kategoriya o'chirish")],
        [KeyboardButton(text='Orqaga')]
    ],
    resize_keyboard=True
)


set_products = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Mahsulotlar ro'yhati"), KeyboardButton(text="Mahsulot qo'shish")],
        [KeyboardButton(text='Orqaga')]
    ],
    resize_keyboard=True
)


async def get_categories_btn():
    keyboard = InlineKeyboardBuilder()
    categories = await db.categories_list()

    for category in categories:
        keyboard.add(InlineKeyboardButton(text=category[1], callback_data=f"cat_{category[0]}"))

    keyboard.add(InlineKeyboardButton(text="Back", callback_data="cat_back"))
    return keyboard.adjust(2).as_markup()


async def get_products_btn(cat_id):
    keyboard = InlineKeyboardBuilder()
    products = await db.get_products(cat_id)

    for product in products:
        keyboard.add(InlineKeyboardButton(text=product[1], callback_data=f"prod_{product[0]}"))

    keyboard.add(InlineKeyboardButton(text="Back", callback_data="prod_back"))
    return keyboard.adjust(2).as_markup()


async def back_inline(cat_id):
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Back", callback_data=f"cat_{cat_id}")]]
    )



async def cart_manage_btn(product_id, qty):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="➖", callback_data=f"cart_minus_{product_id}"),
                InlineKeyboardButton(text=f"{qty} ta", callback_data="none"),
                InlineKeyboardButton(text="➕", callback_data=f"cart_plus_{product_id}")
            ],
            [
                InlineKeyboardButton(text="🛒 Savatga qo'shish", callback_data=f"add_cart_{product_id}")
            ],
            [
                InlineKeyboardButton(text="🗑 O'chirish", callback_data=f"cart_delete_{product_id}")
            ]
        ]
    )



async def add_cart_btn(product_id, category_id):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🛒 Savatga qo'shish",
                    callback_data=f"add_cart_{product_id}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Orqaga",
                    callback_data=f"cat_{category_id}"
                )
            ]
        ]
    )



async def cart_btn():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Buyurtma berish", callback_data="order_now")
            ],
            [
                InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_cart")
            ]
        ]
    )