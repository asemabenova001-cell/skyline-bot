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

# ID Ханаби — все сообщения идут только сюда
HANABI_ID = 5825165518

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

# Команда для включения тихого игнорирования (доступна только админам)
@dp.message(Command("ignore"))
async def ignore_user_cmd(message: types.Message):
    if message.from_user.id in ADMIN_PERSONAS:
        parts = message.text.split()
        if len(parts) > 1:
            try:
                target_id = int(parts[1])
                IGNORED_USERS.add(target_id)
                await message.reply(f"🔇 Пользователь <code>{target_id}</code> добавлен в скрытый игнор. Теперь его сообщения будут «улетать» только для него.", parse_mode="HTML")
            except ValueError:
                await message.reply("⚠️ Неверный формат ID.")
        else:
            await message.reply("⚠️ Укажите ID пользователя после команды, например: `/ignore 123456789`", parse_mode="HTML")

# Команда для отключения игнорирования
@dp.message(Command("unignore"))
async def unignore_user_cmd(message: types.Message):
    if message.from_user.id in ADMIN_PERSONAS:
        parts = message.text.split()
        if len(parts) > 1:
            try:
                target_id = int(parts[1])
                if target_id in IGNORED_USERS:
                    IGNORED_USERS.remove(target_id)
                await message.reply(f"🔊 Пользователь <code>{target_id}</code> убран из игнора.", parse_mode="HTML")
            except ValueError:
                await message.reply("⚠️ Неверный формат ID.")

# 1. ОБРАБОТЧИК /start
@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    if message.chat.type == ChatType.PRIVATE:
        await message.answer(WELCOME_TEXT, parse_mode="HTML")

# 2. ОБРАБОТЧИК ВСЕХ ОСТАЛЬНЫХ СООБЩЕНИЙ
@dp.message()
async def handle_messages(message: types.Message):
    try:
        # Если сообщение пришло в ЛС боту
        if message.chat.type == ChatType.PRIVATE:
            user = message.from_user

            # ПРОВЕРКА НА ИГНОР
            if user.id in IGNORED_USERS:
                await message.reply("Ваше сообщение отправлено администраторам, ожидайте ответа! ｡𖦹°‧")
                return

            # Формируем шапку сообщения
            username_line = f"<b>Юзер:</b> @{user.username}\n" if user.username else ""
            header = (
                f"💌 <b>Пришло новое сообщение:</b>\n"
                f"<b>Имя:</b> {html.escape(user.full_name)}\n"
                f"{username_line}"
                f"<b>ID:</b> <code>{user.id}</code>\n"
                f"────୨ৎ────\n\n"
            )

            # Пересылаем всё как есть Ханаби
            try:
                # Если есть текст — отправляем текст с шапкой
                if message.text:
                    await bot.send_message(
                        chat_id=HANABI_ID,
                        text=header + html.escape(message.text),
                        parse_mode="HTML"
                    )
                else:
                    # Для всего остального (фото, видео, стикеры, гифки, голосовые, документы, премиум-эмодзи и т.д.)
                    # копируем сообщение как есть, а шапку отправляем отдельно
                    await bot.send_message(
                        chat_id=HANABI_ID,
                        text=header,
                        parse_mode="HTML"
                    )
                    await bot.copy_message(
                        chat_id=HANABI_ID,
                        from_chat_id=message.chat.id,
                        message_id=message.message_id
                    )

                await message.reply("Ваше сообщение отправлено администраторам, ожидайте ответа! ｡𖦹°‧")

            except TelegramAPIError as e:
                logging.error(f"Ошибка при пересылке Ханаби: {e}")
                await message.reply("⚠️ Не удалось отправить сообщение. Попробуйте позже.")

        # Если Ханаби отвечает (через Reply)
        elif message.reply_to_message:
            reply_msg = message.reply_to_message
            target_id = None

            target_text = reply_msg.text or reply_msg.caption or ""
            if "ID:" in target_text:
                try:
                    target_id = int(target_text.split("ID:")[1].split()[0].strip())
                except Exception:
                    pass

            if target_id:
                try:
                    admin_id = message.from_user.id
                    persona_name = ADMIN_PERSONAS.get(admin_id, "Администратор")

                    success_reply = "݁ ˖Ი𐑼⋆ успех!~" if admin_id == 5825165518 else "Успешно отправлено!"

                    # Отправляем ответ пользователю — всё, что угодно
                    if message.text:
                        formatted_response = (
                            f"<b>Ответ от {persona_name}:</b>\n\n"
                            f"{html.escape(message.text)}"
                        )
                        await bot.send_message(chat_id=target_id, text=formatted_response, parse_mode="HTML")
                    else:
                        # Для медиа — сначала шапку, потом копируем сообщение
                        await bot.send_message(
                            chat_id=target_id,
                            text=f"<b>Ответ от {persona_name}:</b>",
                            parse_mode="HTML"
                        )
                        await bot.copy_message(
                            chat_id=target_id,
                            from_chat_id=message.chat.id,
                            message_id=message.message_id
                        )

                    await message.reply(success_reply)

                except Exception as send_err:
                    error_msg = (
                        f"⚠️ <b>Ошибка при отправке ответа пользователю!</b>\n"
                        f"<b>ID:</b> <code>{target_id}</code>\n"
                        f"<b>Ошибка:</b> <code>{html.escape(str(send_err))}</code>"
                    )
                    await message.reply(error_msg, parse_mode="HTML")

    except Exception as e:
        logging.error(f"Error handling message: {e}")

async def handle_ping(request):
    return web.Response(text="Bot is running!")

async def main():
    app = web.Application()
    app.router.add_get('/', handle_ping)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', 10000)
    await site.start()

    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
