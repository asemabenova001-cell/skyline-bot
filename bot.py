import asyncio
import logging
import os
import html
from aiohttp import web
from aiogram import Bot, Dispatcher, types
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.exceptions import TelegramAPIError

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("Ошибка: Переменная BOT_TOKEN не найдена в Environment Variables!")

GROUP_ID = -5537118568

# ID каналов для проверки подписки
CHANNEL_LIFE = -1003826940991
CHANNEL_INFO = -1004374326423

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Словарь соответствия Telegram ID администратора и имени его персонажа
ADMIN_PERSONAS = {
    1379515741: "Хелкарт",
    5825165518: "Ханаби",
    1389728660: "Селена",
    691127916: "Берелик",
    1324681606: "Кагура",
    7316096923: "Баданг",
    1406965637: "Ксавьер",
}

# Множество для хранения ID пользователей, находящихся в режиме "тихого игнорирования"
IGNORED_USERS = set()

WELCOME_TEXT = (
    "Чтобы вступить во флуд, заполните анкету.\n"
    "Анкету можете найти в Инфо\n"
    "Инфо ➟ навигация ➟ вступление.\n\n"
    "             ────୨ৎ────\n\n"
    "              нᴀɯи ᴋᴀнᴀᴧы\n"
    "Подписка на каналы обязательна!\n"
    "@SkylineAzure_INFO - инɸо ᴋᴀнᴀᴧ ɸᴧудᴀ\n"
    "@SkylineAzure_LIFE - ᴧᴀйɸ ᴋᴀнᴀᴧ ɸᴧудᴀ"
)

# Функция проверки подписки на канал
async def check_subscription(user_id: int, channel_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=channel_id, user_id=user_id)
        if member.status in ["creator", "administrator", "member",
