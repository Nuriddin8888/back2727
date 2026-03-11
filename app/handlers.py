from aiogram import Router, F, Bot
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, CallbackQuery, ContentType

from config import SUPER_ADMIN

import app.db_setup as db
import app.keyboards as kb

router = Router()




class Registration(StatesGroup):
    first_name = State()
    phone_number = State()


class AddCategory(StatesGroup):
    name = State()
    img = State()


class DeleteCategory(StatesGroup):
    id = State()


class AddProduct(StatesGroup):
    name = State()
    img = State()
    category_id = State()
    price = State()
    description = State()


class AdminManage(StatesGroup):
    add_admin = State()
    remove_admin = State()


class AddReklama(StatesGroup):
    media = State()
    content = State()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    user = await db.check_user(message.from_user.id)

    if user:
        if user[4] == 1:
            await message.answer(
                f"Assalomu alaykum {user[1]}",
                reply_markup=kb.pre_menu_for_admin
            )
        else:
            await message.answer(
                f"Assalomu alaykum {user[1]}",
                reply_markup=kb.pre_menu
            )
    else:
        await message.answer("Ismingizni kiriting")
        await state.set_state(Registration.first_name)


@router.message(Registration.first_name)
async def reg_name(message: Message, state: FSMContext):
    await state.update_data(first_name=message.text)
    await message.answer("Raqamingizni yuboring", reply_markup=kb.phone_num)
    await state.set_state(Registration.phone_number)


@router.message(Registration.phone_number)
async def reg_phone(message: Message, state: FSMContext):
    if message.contact:
        data = await state.get_data()
        await db.create_user(
            first_name=data['first_name'],
            tg_id=message.from_user.id,
            phone_number=message.contact.phone_number
        )
        await state.clear()
        user = await db.check_user(message.from_user.id)

        if user[4] == 1:
            await message.answer("Ro'yxatdan o'tdingiz", reply_markup=kb.pre_menu_for_admin)
        else:
            await message.answer("Ro'yxatdan o'tdingiz", reply_markup=kb.pre_menu)
    else:
        await message.answer("Pastdagi tugmani bosing", reply_markup=kb.phone_num)


@router.message(F.text == "Mening ma'lumotlarim")
async def my_info(message: Message):
    user = await db.check_user(message.from_user.id)
    if user:
        await message.answer(
            f"Ism: {user[1]}\nTelefon: {user[3]}",
            reply_markup=kb.orqaga
        )


@router.message(F.text == "Orqaga")
async def back_main(message: Message):
    user = await db.check_user(message.from_user.id)
    if user and user[4] == 1:
        await message.answer("Menu", reply_markup=kb.pre_menu_for_admin)
    else:
        await message.answer("Menu", reply_markup=kb.pre_menu)


@router.message(F.text == "Botni boshqarish")
async def bot_manage(message: Message):
    user = await db.check_user(message.from_user.id)
    if user and user[4] == 1:
        await message.answer("Admin panel", reply_markup=kb.admin_panel)


@router.message(F.text == "Admin qo'shish")
async def add_admin_start(message: Message, state: FSMContext):
    if message.from_user.id == SUPER_ADMIN:
        await state.set_state(AdminManage.add_admin)
        await message.answer("Admin qilinadigan tg_id ni kiriting")


@router.message(AdminManage.add_admin)
async def add_admin_process(message: Message, state: FSMContext):
    if message.text.isdigit():
        tg_id = int(message.text)
        user = await db.get_user_by_tg_id(tg_id)
        if user:
            await db.add_admin_user(tg_id)
            await message.answer("Admin qo'shildi", reply_markup=kb.admin_panel)
    await state.clear()

@router.message(F.text == "Admin o'chirish")
async def remove_admin_start(message: Message, state: FSMContext):
    if message.from_user.id == SUPER_ADMIN:
        await state.set_state(AdminManage.remove_admin)
        await message.answer("O'chiriladigan admin tg_id ni kiriting")


@router.message(AdminManage.remove_admin)
async def remove_admin_process(message: Message, state: FSMContext):
    if message.text.isdigit():
        tg_id = int(message.text)
        if tg_id != SUPER_ADMIN:
            await db.remove_admin_user(tg_id)
            await message.answer("Admin o'chirildi", reply_markup=kb.admin_panel)
    await state.clear()


@router.message(F.text == "Kategoriyalar")
async def categories_panel(message: Message):
    user = await db.check_user(message.from_user.id)
    if user and user[4] == 1:
        await message.answer("Kategoriya boshqaruvi", reply_markup=kb.set_categories)


@router.message(F.text == "Kategoriyalar ro'yhati")
async def category_list(message: Message):
    categories = await db.categories_list()
    if categories:
        text = ""
        for category in categories:
            text += f"{category[0]}. {category[1]}\n"
        await message.answer(text, reply_markup=kb.set_categories)
    else:
        await message.answer("Kategoriya yo'q", reply_markup=kb.set_categories)


@router.message(F.text == "Kategoriya qo'shish")
async def add_category_start(message: Message, state: FSMContext):
    await state.set_state(AddCategory.name)
    await message.answer("Kategoriya nomini kiriting")


@router.message(AddCategory.name)
async def add_category_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(AddCategory.img)
    await message.answer("Rasm yuboring")


@router.message(AddCategory.img)
async def add_category_img(message: Message, state: FSMContext):
    if message.photo:
        data = await state.get_data()
        await db.create_category(data['name'], message.photo[-1].file_id)
        await message.answer("Kategoriya qo'shildi", reply_markup=kb.set_categories)
        await state.clear()


@router.message(F.text == "Kategoriya o'chirish")
async def delete_category_start(message: Message, state: FSMContext):
    categories = await db.categories_list()
    if categories:
        text = ""
        for category in categories:
            text += f"{category[0]}. {category[1]}\n"
        await message.answer(text + "\nID kiriting")
        await state.set_state(DeleteCategory.id)


@router.message(DeleteCategory.id)
async def delete_category_process(message: Message, state: FSMContext):
    if message.text.isdigit():
        await db.delete_category(int(message.text))
        await message.answer("O'chirildi", reply_markup=kb.set_categories)
    await state.clear()


@router.message(F.text == "Mahsulotlar")
async def products_panel(message: Message):
    await message.answer("Mahsulotlar", reply_markup=kb.set_products)


@router.message(F.text == "Mahsulotlar ro'yhati")
async def product_list(message: Message):
    products = await db.products_list()
    if products:
        text = ""
        for product in products:
            text += f"{product[0]}. {product[1]}\n"
        await message.answer(text, reply_markup=kb.set_products)
    else:
        await message.answer("Mahsulot yo'q", reply_markup=kb.set_products)


@router.message(F.text == "Mahsulot qo'shish")
async def add_product_start(message: Message, state: FSMContext):
    await state.set_state(AddProduct.name)
    await message.answer("Mahsulot nomi")


@router.message(AddProduct.name)
async def add_product_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(AddProduct.img)
    await message.answer("Rasm yuboring")

@router.message(AddProduct.img)
async def add_product_img(message: Message, state: FSMContext):
    if message.photo:
        await state.update_data(img=message.photo[-1].file_id)
        categories = await db.categories_list()
        text = ""
        for category in categories:
            text += f"{category[0]}. {category[1]}\n"
        await message.answer(text + "\nKategoriya ID kiriting")
        await state.set_state(AddProduct.category_id)


@router.message(AddProduct.category_id)
async def add_product_category(message: Message, state: FSMContext):
    if message.text.isdigit():
        await state.update_data(category_id=int(message.text))
        await message.answer("Narx kiriting")
        await state.set_state(AddProduct.price)


@router.message(AddProduct.price)
async def add_product_price(message: Message, state: FSMContext):
    if message.text.isdigit():
        await state.update_data(price=int(message.text))
        await message.answer("Izoh kiriting")
        await state.set_state(AddProduct.description)


@router.message(AddProduct.description)
async def add_product_desc(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    data = await state.get_data()
    await db.create_product(
        data['name'],
        data['img'],
        data['category_id'],
        data['price'],
        data['description']
    )
    await message.answer("Mahsulot qo'shildi", reply_markup=kb.set_products)
    await state.clear()


@router.message(F.text == "Menu")
async def menu(message: Message):
    await message.answer("Kategoriyalar", reply_markup=await kb.get_categories_btn())


@router.callback_query(F.data.startswith("cat_"))
async def cat_query(query: CallbackQuery):
    await query.answer()
    data = query.data.replace("cat_", "")
    if data == "back":
        await query.message.answer("Menu", reply_markup=kb.pre_menu)
    else:
        category = await db.get_category(int(data))
        if category:
            await query.message.answer_photo(
                photo=category[2],
                caption=category[1],
                reply_markup=await kb.get_products_btn(category[0])
            )


@router.callback_query(F.data.startswith("prod_"))
async def prod_query(query: CallbackQuery):
    await query.answer()

    data = query.data.replace("prod_", "")

    if data == "back":
        await query.message.answer(
            "Kategoriyalar",
            reply_markup=await kb.get_categories_btn()
        )

    else:
        product = await db.get_product(int(data))

        if product:
            user_id = query.from_user.id

            qty = db.get_cart_qty(user_id, product[0]) or 1
            total_price = product[4] * qty

            text = f"""
{product[1]}

{product[5]}

💰 Narxi: {product[4]} so'm
🛒 Soni: {qty}
💵 Jami: {total_price} so'm
"""

            await query.message.answer_photo(
                photo=product[2],
                caption=text,
                reply_markup=await kb.cart_manage_btn(product[0], qty)
            )


@router.callback_query(F.data.startswith("add_cart_"))
async def add_cart_handler(query: CallbackQuery):
    product_id = int(query.data.split("_")[2])
    user_id = query.from_user.id

    db.add_to_cart(user_id, product_id)

    qty = db.get_cart_qty(user_id, product_id)

    await query.answer("✅ Savatga qo'shildi")

    try:
        await query.message.edit_reply_markup(
            reply_markup=await kb.cart_manage_btn(product_id, qty)
        )
    except:
        pass


@router.callback_query(F.data.startswith("cart_plus_"))
async def plus_handler(query: CallbackQuery):
    await query.answer()

    product_id = int(query.data.split("_")[2])
    user_id = query.from_user.id

    db.cart_plus(user_id, product_id)

    qty = db.get_cart_qty(user_id, product_id)
    product = await db.get_product(product_id)

    total_price = product[4] * qty

    text = f"""
{product[1]}

{product[5]}

💰 Narxi: {product[4]} so'm
🛒 Soni: {qty}
💵 Jami: {total_price} so'm
"""

    await query.message.edit_caption(
        caption=text,
        reply_markup=await kb.cart_manage_btn(product_id, qty)
    )

@router.callback_query(F.data.startswith("cart_minus_"))
async def minus_handler(query: CallbackQuery):
    await query.answer()

    product_id = int(query.data.split("_")[2])
    user_id = query.from_user.id

    db.cart_minus(user_id, product_id)

    qty = db.get_cart_qty(user_id, product_id)
    product = await db.get_product(product_id)

    total_price = product[4] * qty

    text = f"""
{product[1]}

{product[5]}

💰 Narxi: {product[4]} so'm
🛒 Soni: {qty}
💵 Jami: {total_price} so'm
"""

    await query.message.edit_caption(
        caption=text,
        reply_markup=await kb.cart_manage_btn(product_id, qty)
    )



@router.message(F.text == "Savatcha 🛒")
async def show_cart(message: Message):
    user_id = message.from_user.id

    cart = db.get_user_cart(user_id)

    if not cart:
        await message.answer("🛒 Savatchangiz bo'sh")
        return

    text = "🛒 Savatchangiz:\n\n"

    total = 0

    for name, price, qty in cart:
        item_total = price * qty
        total += item_total

        text += f"""
📦 {name}
💰 {price} so'm
🔢 {qty} ta
💵 {item_total} so'm

"""

    text += f"\n💳 Jami: {total} so'm"

    await message.answer(
        text,
        reply_markup=await kb.cart_btn()
    )


@router.callback_query(F.data == "cancel_cart")
async def cancel_cart(query: CallbackQuery):
    user_id = query.from_user.id

    db.clear_cart(user_id)

    await query.answer("Savatcha tozalandi")
    await query.message.delete()


@router.callback_query(F.data.startswith('cart_delete_'))
async def delete_handler(query: CallbackQuery):
    await query.answer()

    product_id = int(query.data.split("_")[2])
    user_id = query.from_user.id

    db.cart_delete(user_id, product_id)

    await query.message.delete()



@router.callback_query(F.data == "order_now")
async def order_now_handler(query: CallbackQuery, bot: Bot):
    user_id = query.from_user.id
    user = await db.get_user_by_tg_id(user_id)

    cart = db.get_user_cart(user_id)

    text = "🛒 Yangi Buyurtma:\n\n"

    total = 0

    for name, price, qty in cart:
        item_total = price * qty
        total += item_total

        text += f"""
🆔 {user[2]}
👤 {user[1]}
📞 {user[3]}
📦 {name}
💰 {price} so'm
🔢 {qty} ta
💵 {item_total} so'm

"""

    text += f"\n💳 Jami: {total} so'm"

    await bot.send_message(chat_id=SUPER_ADMIN, text=text)

    await query.message.answer("Buyurtmangiz qabul qilindi Adminlar siz bilan bog'lanishadi")


@router.message(F.text == "Reklama Qo'shish")
async def reklama_handler(message: Message, state: FSMContext):
    await message.answer("Reklama rasmini yoki videosini yuboring")
    await state.set_state(AddReklama.media)



@router.message(AddReklama.media)
async def get_reklama_media(message: Message, state: FSMContext):

    if message.content_type == ContentType.PHOTO:
        photo_id = message.photo[-1].file_id
        await state.update_data(media_type="photo", file_id=photo_id)
        await message.answer("Rasm qo'shildi endi matn yuboring")
        await state.set_state(AddReklama.content)

    elif message.content_type == ContentType.VIDEO:
        video_id = message.video.file_id
        await state.update_data(media_type="video", file_id=video_id)
        await message.answer("Video qo'shildi endi matn yuboring")
        await state.set_state(AddReklama.content)

    else:
        await message.answer("Iltimos rasm yoki video yuboring")




@router.message(AddReklama.content)
async def get_reklama_content(message: Message, state: FSMContext, bot: Bot):
    content = message.text
    data = await state.get_data()
    users = await db.get_all_user() 

    for user in users:
        try:
            tg_id = user[0]

            if data["media_type"] == "photo":
                await bot.send_photo(
                    chat_id=tg_id,
                    photo=data["file_id"],
                    caption=content
                )

            elif data["media_type"] == "video":
                await bot.send_video(
                    chat_id=tg_id,
                    video=data["file_id"],
                    caption=content
                )

        except:
            pass

    await message.answer("Reklama barcha userlarga yuborildi")
    await state.clear() 