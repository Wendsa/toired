
          
import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())


# =========================
# КАТАЛОГ ТОВАРОВ
# =========================

PRODUCTS = {
    "music": {
        "name": "Музыкальный бот",
        "category": "bots",
        "price": "от 500 ₽",
        "description": "Музыкальный Telegram-бот под ваши задачи.",
        "photo": ""
    },

    "admin": {
        "name": "Административный бот",
        "category": "bots",
        "price": "от 700 ₽",
        "description": "Автоматизация управления Telegram-сообществом.",
        "photo": ""
    },

    "custom": {
        "name": "Бот на заказ",
        "category": "bots",
        "price": "Договорная",
        "description": "Разработка индивидуального Telegram-бота.",
        "photo": ""
    },

    "hosting": {
        "name": "Хостинг ботов",
        "category": "servers",
        "price": "от 100 ₽",
        "description": "Размещение и обслуживание Telegram-ботов.",
        "photo": ""
    },

    "server": {
        "name": "Сервер на заказ",
        "category": "servers",
        "price": "Договорная",
        "description": "Настройка сервера под ваши задачи.",
        "photo": ""
    }
}


# =========================
# СОСТОЯНИЯ ЗАКАЗА
# =========================

class Order(StatesGroup):
    contact = State()


# =========================
# КЛАВИАТУРЫ
# =========================

def kb(rows):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=text,
                    callback_data=data
                )
                for text, data in row
            ]
            for row in rows
        ]
    )


def main_menu():
    return kb([
        [("⭐ Магазин", "shop")],
        [("🤖 Наши боты", "bots")],
        [("🖥 Наши серверы", "servers")],
        [("💬 Поддержка", "support")]
    ])


def category_menu(category):
    rows = []

    for key, product in PRODUCTS.items():
        if product["category"] == category:
            rows.append([
                (
                    product["name"],
                    f"product:{key}"
                )
            ])

    rows.append([("↩️ Назад", "home")])

    return kb(rows)


# =========================
# ПОЛУЧЕНИЕ STICKER ID
# =========================

@dp.message(F.sticker)
async def get_sticker(message: Message):
    sticker = message.sticker

    await message.answer(
        "✅ Стикер получен!\n\n"
        f"Тип: {sticker.type}\n"
        f"Формат: {sticker.format}\n"
        f"File ID:\n{sticker.file_id}"
    )


# =========================
# START
# =========================

@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()

    await message.answer(
        "👋 Добро пожаловать в TOIRED!\n\n"
        "Выберите интересующий вас раздел:",
        reply_markup=main_menu()
    )


# =========================
# ГЛАВНОЕ МЕНЮ
# =========================

@dp.callback_query(F.data == "home")
async def home(call: CallbackQuery, state: FSMContext):
    await state.clear()

    await call.message.edit_text(
        "🏠 Главное меню\n\nВыберите раздел:",
        reply_markup=main_menu()
    )

    await call.answer()


# =========================
# МАГАЗИН
# =========================

@dp.callback_query(F.data == "shop")
async def shop(call: CallbackQuery):
    await call.message.edit_text(
        "⭐ МАГАЗИН TOIRED\n\n"
        "Выберите категорию товаров:",
        reply_markup=kb([
            [("🤖 Боты", "bots")],
            [("🖥 Серверы", "servers")],
            [("↩️ Назад", "home")]
        ])
    )

    await call.answer()


# =========================
# КАТЕГОРИИ
# =========================

@dp.callback_query(F.data.in_({"bots", "servers"}))
async def category(call: CallbackQuery):
    if call.data == "bots":
        title = "🤖 КАТАЛОГ БОТОВ"
    else:
        title = "🖥 КАТАЛОГ СЕРВЕРОВ"

    await call.message.edit_text(
        f"{title}\n\nВыберите товар:",
        reply_markup=category_menu(call.data)
    )

    await call.answer()


# =========================
# КАРТОЧКИ ТОВАРОВ
# =========================

@dp.callback_query(F.data.startswith("product:"))
async def product(call: CallbackQuery):

    product_id = call.data.split(":")[1]
    item = PRODUCTS.get(product_id)

    if not item:
        await call.answer("Товар не найден", show_alert=True)
        return

    text = (
        f"🛍 {item['name']}\n\n"
        f"📝 {item['description']}\n\n"
        f"💰 Цена: {item['price']}"
    )

    buttons = kb([
        [("🛒 Приобрести", f"order:{product_id}")],
        [("↩️ Назад", item["category"])]
    ])

    await call.message.delete()

    if item["photo"]:
        await call.message.answer_photo(
            photo=item["photo"],
            caption=text,
            reply_markup=buttons
        )
    else:
        await call.message.answer(
            text,
            reply_markup=buttons
        )

    await call.answer()


# =========================
# ОФОРМЛЕНИЕ ЗАКАЗА
# =========================

@dp.callback_query(F.data.startswith("order:"))
async def order_start(call: CallbackQuery, state: FSMContext):

    product_id = call.data.split(":")[1]

    if product_id not in PRODUCTS:
        await call.answer("Товар не найден")
        return

    await state.update_data(product_id=product_id)
    await state.set_state(Order.contact)

    await call.message.answer(
        "🛒 ОФОРМЛЕНИЕ ЗАКАЗА\n\n"
        f"Товар: {PRODUCTS[product_id]['name']}\n"
        f"Цена: {PRODUCTS[product_id]['price']}\n\n"
        "Отправьте ваш Telegram username "
        "или удобный способ связи.\n\n"
        "Напишите /cancel для отмены."
    )

    await call.answer()


# =========================
# ПОЛУЧЕНИЕ КОНТАКТА
# =========================

@dp.message(Order.contact)
async def order_contact(message: Message, state: FSMContext):

    if message.text == "/cancel":
        await state.clear()

        await message.answer(
            "❌ Заказ отменён.",
            reply_markup=main_menu()
        )
        return

    if not message.text or len(message.text) > 200:
        await message.answer("Отправьте корректный текстовый контакт.")
        return

    data = await state.get_data()

    product = PRODUCTS[data["product_id"]]

    if ADMIN_ID == 0:
        await message.answer(
            "⚠️ Заказы пока не настроены. "
            "Администратор должен добавить ADMIN_ID."
        )
        await state.clear()
        return

    username = (
        f"@{message.from_user.username}"
        if message.from_user.username
        else "Отсутствует"
    )

    await bot.send_message(
        ADMIN_ID,
        "🔔 НОВЫЙ ЗАКАЗ!\n\n"
        f"📦 Товар: {product['name']}\n"
        f"💰 Цена: {product['price']}\n"
        f"👤 Пользователь: {username}\n"
        f"🆔 ID: {message.from_user.id}\n"
        f"📞 Контакт: {message.text}"
    )

    await message.answer(
        "✅ Заявка успешно отправлена!\n\n"
        "Администратор свяжется с вами.",
        reply_markup=main_menu()
    )

    await state.clear()


# =========================
# ПОДДЕРЖКА
# =========================

@dp.callback_query(F.data == "support")
async def support(call: CallbackQuery):

    await call.message.edit_text(
        "💬 ПОДДЕРЖКА TOIRED\n\n"
        "По вопросам сотрудничества и заказов "
        "обратитесь к администратору.",
        reply_markup=kb([
            [("↩️ Назад", "home")]
        ])
    )

    await call.answer()


# =========================
# ЗАПУСК
# =========================

async def main():

    if not TOKEN:
        raise RuntimeError("BOT_TOKEN не задан!")

    print("TOIRED BOT запущен!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
    
