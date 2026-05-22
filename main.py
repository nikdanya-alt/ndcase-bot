from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
import asyncio
import sqlite3
import random
import os

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

conn = sqlite3.connect("ndcase.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    balance INTEGER DEFAULT 1500,
    total_opened INTEGER DEFAULT 0
)
""")
conn.commit()

skins = [
    ("AK-47 | Redline", 1200),
    ("AWP | Asiimov", 2400),
    ("M4A1-S | Hyper Beast", 1800),
    ("USP-S | Kill Confirmed", 1500),
    ("Glock-18 | Fade", 3000)
]

@dp.message(Command("start"))
async def start(message: types.Message):
    user_id = message.from_user.id
    username = message.from_user.username

    cur.execute(
        "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
        (user_id, username)
    )
    conn.commit()

    await message.answer(
        "🎁 Добро пожаловать в NDcase!\n\n"
        "💰 Стартовый баланс: 1500 ₽\n"
        "📦 Открывай кейсы командой /case\n"
        "👤 Профиль: /profile"
    )

@dp.message(Command("profile"))
async def profile(message: types.Message):
    user_id = message.from_user.id

    cur.execute(
        "SELECT balance, total_opened FROM users WHERE user_id = ?",
        (user_id,)
    )

    data = cur.fetchone()

    if data:
        balance, opened = data

        await message.answer(
            f"👤 Профиль\n\n"
            f"💰 Баланс: {balance} ₽\n"
            f"📦 Открыто кейсов: {opened}"
        )

@dp.message(Command("case"))
async def open_case(message: types.Message):
    user_id = message.from_user.id

    cur.execute(
        "SELECT balance, total_opened FROM users WHERE user_id = ?",
        (user_id,)
    )

    data = cur.fetchone()

    if not data:
        return

    balance, opened = data

    case_price = 300

    if balance < case_price:
        await message.answer("❌ Недостаточно денег.")
        return

    skin = random.choice(skins)
    skin_name = skin[0]
    skin_price = skin[1]

    new_balance = balance - case_price + skin_price

    cur.execute(
        "UPDATE users SET balance = ?, total_opened = ? WHERE user_id = ?",
        (new_balance, opened + 1, user_id)
    )

    conn.commit()

    await message.answer(
        f"🎉 Ты открыл кейс!\n\n"
        f"🔫 Выпало: {skin_name}\n"
        f"💵 Цена предмета: {skin_price} ₽\n"
        f"💰 Новый баланс: {new_balance} ₽"
    )

async def main():
    print("Bot started")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())