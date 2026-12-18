import random
import aiohttp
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

# Категории и темы интересных фактов
categories = {
    "Космос": [
        "Юпитер",
        "Марс",
        "Чёрная дыра",
        "Солнце",
        "Млечный Путь",
        "Нейтронная звезда"
    ],
    "Животные": [
        "Синий кит",
        "Гепард",
        "Осьминоги",
        "Большая панда",
        "Белый медведь",
        "Косатка"
    ],
    "География": [
        "Байкал",
        "Эверест",
        "Марианская впадина",
        "Антарктида",
        "Сахара",
        "Тихий океан"
    ],
    "Наука": [
        "Атом",
        "ДНК",
        "Фотосинтез",
        "Гравитация",
        "Электричество",
        "Скорость света"
    ]
}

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

# Получение информации из Википедии
async def get_fact(topic):
    url = "https://ru.wikipedia.org/w/api.php"

    params = {
        "action": "query",
        "format": "json",
        "prop": "extracts",
        "exintro": 1,
        "explaintext": 1,
        "redirects": 1,
        "titles": topic
    }

    headers = {
        "User-Agent": "JothceiFactsBot/1.0 (https://github.com/Jothcei/labs)"
    }

    timeout = aiohttp.ClientTimeout(total=10)

    async with aiohttp.ClientSession(
        headers=headers, timeout=timeout
    ) as session:
        async with session.get(url, params=params) as response:
            response.raise_for_status()
            data = await response.json()

    pages = data["query"]["pages"]
    page = next(iter(pages.values()))
    text = page.get("extract", "").strip()

    if not text:
        raise ValueError("Информация не найдена.")

    return text.split("\n")[0]

# Отправка случайного факта
@dp.message(Command("fact"))
@dp.message(F.text == "🎲 Случайный факт")
async def send_fact(message: Message):
    try:
        category = random.choice(list(categories))
        topic = random.choice(categories[category])

        fact = await get_fact(topic)

        await message.answer(
            f"📚 Категория: {category}\n"
            f"💡 Тема: {topic}\n\n"
            f"{fact}"
        )

    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
        await message.answer(
            "Не удалось получить факт. Попробуйте позже."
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