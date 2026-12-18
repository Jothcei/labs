import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, KeyboardButton, ReplyKeyboardMarkup
from dotenv import load_dotenv


# Загрузка токена из файла .env
load_dotenv()
token = os.getenv("BOT_TOKEN")

# Создание диспетчера
dp = Dispatcher()

# Главное меню бота
keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎲 Случайный факт")],
        [
            KeyboardButton(text="⚙️ Настройки"),
            KeyboardButton(text="ℹ️ Справка")
        ]
    ],
    resize_keyboard=True
)

# Обработка команды /start
@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! Я бот интересных фактов.\n"
        "Со мной ты сможешь узнать много нового!\n\n"
        "Выбери действие в меню ниже.",
        reply_markup=keyboard
    )

# Обработка команды и кнопки справки
@dp.message(Command("help"))
@dp.message(F.text == "ℹ️ Справка")
async def show_help(message: Message):
    await message.answer(
        "ℹ️ Справка\n\n"
        "Этот бот позволяет узнавать интересные факты.\n\n"
        "Доступные команды:\n"
        "/start — главное меню\n"
        "/fact — случайный факт\n"
        "/settings — настройки\n"
        "/help — справка\n\n"
        "Также можно использовать кнопки меню."
    )

# Запуск бота
async def main():
    if not token:
        print("Ошибка: токен бота не найден.")
        return

    bot = Bot(token=token)
    print("Бот запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())