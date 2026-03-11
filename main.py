import asyncio
import logging

from aiogram import Bot, Dispatcher

from aiogram.client.session.aiohttp import AiohttpSession
from app.db_setup import db_start
from app.handlers import router
from config import TOKEN

PROXY_URL = "http://proxy.server:3128"
session = AiohttpSession(proxy=PROXY_URL)

bot = Bot(token=TOKEN, session=session)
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
