
import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()


def keyboard(rows):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=name, callback_data=data)
         for name, data in row]
        for row in rows
    ])


def main_menu():
    return keyboard([
        [("⭐ Магазин", "shop")],
        [("🤖 Наши боты", "bots")],
        [("🖥 Наши серверы", "servers")],
        [("💬 Поддержка", "support")]
    ])


def back_menu(destination="home"):
    return keyboard([
        [("↩️ Назад", destination)]
    ])


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👋 Добро пожаловать в TOIRED!\n\n"
        "Выберите интересующий вас раздел:",
        reply_markup=main_menu()
    )


@dp.callback_query(F.data == "home")
async def home(call: CallbackQuery):
    await call.message.edit_text(
        "🏠 Главное меню\n\nВыберите раздел:",
        reply_markup=main_menu()
    )
    await call.answer()


@dp.callback_query(F.data == "shop")
async def shop(call: CallbackQuery):
    await call.message.edit_text(
        "⭐ МАГАЗИН\n\n"
        "Здесь вы можете приобрести наши услуги.",
        reply_markup=keyboard([
            [("🤖 Боты", "bots")],
            [("🖥 Серверы", "servers")],
            [("↩️ Назад", "home")]
        ])
    )
    await call.answer()


@dp.callback_query(F.data == "bots")
async def bots(call: CallbackQuery):
    await call.message.edit_text(
        "🤖 НАШИ БОТЫ\n\n"
        "Выберите категорию:",
        reply_markup=keyboard([
            [("🎵 Музыкальные боты", "music")],
            [("🛡 Административные боты", "admin")],
            [("⚙️ Боты на заказ", "custom")],
            [("↩️ Назад", "home")]
        ])
    )
    await call.answer()


@dp.callback_query(F.data == "servers")
async def servers(call: CallbackQuery):
    await call.message.edit_text(
        "🖥 НАШИ СЕРВЕРЫ\n\n"
        "Выберите нужную услугу:",
        reply_markup=keyboard([
            [("☁️ Хостинг ботов", "hosting")],
            [("⚙️ Сервер на заказ", "server_custom")],
            [("↩️ Назад", "home")]
        ])
    )
    await call.answer()


@dp.callback_query(F.data.in_({
    "music", "admin", "custom",
    "hosting", "server_custom"
}))
async def product(call: CallbackQuery):
    products = {
        "music": (
            "🎵 МУЗЫКАЛЬНЫЕ БОТЫ",
            "Музыкальные боты для Telegram."
        ),
        "admin": (
            "🛡 АДМИНИСТРАТИВНЫЕ БОТЫ",
            "Боты для управления и автоматизации."
        ),
        "custom": (
            "⚙️ БОТЫ НА ЗАКАЗ",
            "Создадим бота по вашему техническому заданию."
        ),
        "hosting": (
            "☁️ ХОСТИНГ БОТОВ",
            "Размещение и обслуживание Telegram-ботов."
        ),
        "server_custom": (
            "🖥 СЕРВЕР НА ЗАКАЗ",
            "Настройка сервера под ваши задачи."
        )
    }

    title, description = products[call.data]

    await call.message.edit_text(
        f"{title}\n\n{description}\n\n"
        "Для заказа обратитесь в поддержку.",
        reply_markup=keyboard([
            [("🛒 Приобрести", "support")],
            [("↩️ Назад", "shop")]
        ])
    )
    await call.answer()


@dp.callback_query(F.data == "support")
async def support(call: CallbackQuery):
    await call.message.edit_text(
        "💬 ПОДДЕРЖКА\n\n"
        "По вопросам покупки и сотрудничества "
        "обратитесь к администратору TOIRED.\n\n"
        "Контакт администратора добавим позже.",
        reply_markup=back_menu("home")
    )
    await call.answer()


async def main():
    if not TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN!")

    print("TOIRED BOT запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
          
