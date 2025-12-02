import asyncio
from datetime import datetime
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv
import os

# -----------------------------
# ЛОГИРОВАНИЕ
# -----------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# -----------------------------
# Настройки и загрузка токена
# -----------------------------
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)

dp = Dispatcher()
scheduler = AsyncIOScheduler()


# -----------------------------
# Уведомления
# -----------------------------
async def send_khachapuri():
    logger.info("Отправляю хачапурное уведомление...")
    await bot.send_message(CHAT_ID, "🥐 Сегодня хачапурный день! Каждый четверг — праздник!")


async def send_hinkali():
    today = datetime.now().day
    if str(today).endswith("9"):
        logger.info("Отправляю хинкальное уведомление...")
        await bot.send_message(CHAT_ID, "🥟 Сегодня хинкальный день! Все числа на 9 — наш праздник!")


# -----------------------------
# Основной запуск
# -----------------------------
async def main():
    logger.info("Бот запускается...")

    # Планировщик
    scheduler.add_job(send_khachapuri, CronTrigger(day_of_week="thu", hour=10, minute=0))
    scheduler.add_job(send_hinkali, CronTrigger(hour=10, minute=5))
    scheduler.start()

    # Тестовое сообщение
    await bot.send_message(CHAT_ID, "🔔 Бот запущен и работает!")

    logger.info("Polling запущен, бот игнорирует входящие сообщения")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
