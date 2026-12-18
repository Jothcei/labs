import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from dotenv import load_dotenv


# Загрузка токена из файла .env
load_dotenv()
token = os.getenv("BOT_TOKEN")

# Создание диспетчера
dp = Dispatcher()


# Обработка команды /start
@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! Я бот интересных фактов.\n"
        "Со мной ты сможешь узнать много нового!"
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