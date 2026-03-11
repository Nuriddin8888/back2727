import asyncio
import logging

from aiogram import Bot, Dispatcher

from app.db_setup import db_start
from app.handlers import router
from config import TOKEN



bot = Bot(token=TOKEN)
dp = Dispatcher()


async def on_startup():
    logging.basicConfig(level=logging.INFO)
    await db_start()
    print("Database started up successfully")


async def main():
    try:
        print('bot is running...')
        dp.include_router(router)
        await on_startup()
        await dp.start_polling(bot)
    finally:
        print('bot stopped')
        await bot.session.close()


if __name__ == '__main__':
    asyncio.run(main())
