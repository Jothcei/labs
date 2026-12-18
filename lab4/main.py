import asyncio
import json
import os
import random
from pathlib import Path

import aiohttp
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup
from dotenv import load_dotenv


# Загрузка токена из файла .env
load_dotenv()
token = os.getenv("BOT_TOKEN")

# Создание диспетчера
dp = Dispatcher()

# Путь к файлу настроек
SETTINGS_FILE = Path(__file__).with_name("settings.json")


# Загрузка настроек пользователей
def load_settings():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Неверный формат настроек.")

        return {
            int(user_id): category
            for user_id, category in data.items()
            if category in list(categories) + ["Все категории"]
        }

    except FileNotFoundError:
        return {}

    except (OSError, ValueError) as error:
        print("Ошибка загрузки настроек:", error)
        return {}


# Сохранение настроек пользователей
def save_settings(settings):
    temp_file = SETTINGS_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(settings, file, ensure_ascii=False, indent=4)

    temp_file.replace(SETTINGS_FILE)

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

user_settings = load_settings()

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

# Клавиатура выбора категории
settings_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="Космос"),
            KeyboardButton(text="Животные")
        ],
        [
            KeyboardButton(text="География"),
            KeyboardButton(text="Наука")
        ],
        [KeyboardButton(text="Все категории")]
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

    pages = data.get("query", {}).get("pages")

    if not pages:
        raise ValueError("Не удалось получить данные из Википедии.")

    page = next(iter(pages.values()))
    text = page.get("extract", "").strip()

    if not text:
        raise ValueError("Информация не найдена.")

    fact = text.split("\n")[0]

    if len(fact) > 3500:
        fact = fact[:3500] + "..."

    return fact

# Отправка случайного факта
@dp.message(Command("fact"))
@dp.message(F.text == "🎲 Случайный факт")
async def send_fact(message: Message):
    try:
        user_id = message.from_user.id
        category = user_settings.get(user_id, "Все категории")

        if category == "Все категории":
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

# Открытие настроек
@dp.message(Command("settings"))
@dp.message(F.text == "⚙️ Настройки")
async def show_settings(message: Message):
    user_id = message.from_user.id
    category = user_settings.get(user_id, "Все категории")

    await message.answer(
        f"⚙️ Текущая категория: {category}\n\n"
        "Выберите интересующую категорию:",
        reply_markup=settings_keyboard
    )

# Выбор и сохранение категории фактов
@dp.message(F.text.in_(list(categories) + ["Все категории"]))
async def select_category(message: Message):
    user_id = message.from_user.id

    new_settings = user_settings.copy()
    new_settings[user_id] = message.text

    try:
        save_settings(new_settings)
    except OSError:
        await message.answer("Не удалось сохранить настройки.")
        return

    user_settings[user_id] = message.text

    await message.answer(
        f"✅ Выбрана категория: {message.text}",
        reply_markup=keyboard
    )

# Обработка неизвестных сообщений
@dp.message()
async def unknown_message(message: Message):
    await message.answer(
        "Я не понимаю эту команду.\n"
        "Используйте кнопки меню или команду /help.",
        reply_markup=keyboard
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
