import asyncio
from datetime import datetime, timezone
import pytz
import logging
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv
import os
import sys


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

if not BOT_TOKEN or not CHAT_ID:
    logger.error("Отсутствуют BOT_TOKEN или CHAT_ID в переменных окружения")
    sys.exit(1)

MOSCOW_TZ = pytz.timezone('Europe/Moscow')

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)

scheduler = AsyncIOScheduler(timezone=MOSCOW_TZ)

async def send_khachapuri():
    try:
        moscow_time = datetime.now(MOSCOW_TZ)
        logger.info(f"Отправляю хачапурное уведомление... (Время в Москве: {moscow_time.strftime('%H:%M')})")
        await bot.send_message(CHAT_ID, "🥐 Сегодня хачапурный день! Каждый четверг — праздник!")
        logger.info("Хачапурное уведомление отправлено успешно")
    except Exception as e:
        logger.error(f"Ошибка при отправке хачапурного уведомления: {e}")


async def send_hinkali():
    try:
        moscow_time = datetime.now(MOSCOW_TZ)
        today = moscow_time.day

        logger.info(f"Проверяю хинкальный день... Сегодня {today}-е число (Москва)")

        if str(today).endswith("9"):
            logger.info(f"Отправляю хинкальное уведомление (сегодня {today}-е число)...")
            await bot.send_message(CHAT_ID, "🥟 Сегодня хинкальный день! Все числа на 9 — наш праздник!")
            logger.info("Хинкальное уведомление отправлено успешно")
        else:
            logger.info(f"Сегодня {today}-е число, хинкальное уведомление не требуется")
    except Exception as e:
        logger.error(f"Ошибка при отправке хинкального уведомления: {e}")


async def send_test_message():
    try:
        moscow_time = datetime.now(MOSCOW_TZ)
        logger.info(f"Отправляю тестовое сообщение... (Время в Москве: {moscow_time})")
        await bot.send_message(CHAT_ID, f"🔔 Бот запущен и работает!\n"
                                        f"⏰ Текущее время в Москве: {moscow_time.strftime('%H:%M')}\n"
                                        f"📅 Дата: {moscow_time.strftime('%d.%m.%Y')}")
        logger.info("Тестовое сообщение отправлено успешно")
    except Exception as e:
        logger.error(f"Ошибка при отправке тестового сообщения: {e}")


async def main():
    current_time = datetime.now(MOSCOW_TZ)
    logger.info(f"Бот запускается...")
    logger.info(f"Текущее время в Москве: {current_time}")
    logger.info(f"UTC время: {datetime.now(timezone.utc)}")

    try:
        me = await bot.get_me()
        logger.info(f"Бот успешно подключен: @{me.username} ({me.id})")
    except Exception as e:
        logger.error(f"Ошибка подключения к Telegram API: {e}")
        await bot.session.close()
        return

    await send_test_message()

    scheduler.add_job(
        send_khachapuri,
        CronTrigger(day_of_week="thu", hour=12, minute=0, timezone=MOSCOW_TZ),
        id="khachapuri_job",
        replace_existing=True,
        name="Хачапури каждый четверг 12:00 МСК"
    )

    scheduler.add_job(
        send_hinkali,
        CronTrigger(hour=12, minute=5, timezone=MOSCOW_TZ),
        id="hinkali_job",
        replace_existing=True,
        name="Хинкали каждый день 12:05 МСК"
    )

    scheduler.start()
    logger.info("Планировщик запущен с временной зоной Europe/Moscow")

    logger.info("--- Запланированные задачи ---")
    for job in scheduler.get_jobs():
        next_run = job.next_run_time.astimezone(MOSCOW_TZ) if job.next_run_time else "Не запланировано"
        logger.info(f"Задача: {job.name}")
        logger.info(f"  ID: {job.id}")
        logger.info(f"  Следующее выполнение (МСК): {next_run}")
    logger.info("------------------------------")

    try:
        while True:
            await asyncio.sleep(3600)
    except (KeyboardInterrupt, SystemExit):
        logger.info("Получен сигнал завершения...")
    finally:
        scheduler.shutdown()
        await bot.session.close()
        logger.info("Бот завершил работу")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
