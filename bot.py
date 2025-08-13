import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.enums.content_type import ContentType
from aiogram.filters import Command, CommandStart
from aiogram.types import LabeledPrice, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.client.session.aiohttp import AiohttpSession

from db import init_db, register_user, get_balance, update_balance

API_TOKEN = 'TG_TOKEN' 
PAYMENTS_PROVIDER_TOKEN = "PAYMENT_PROVIDER_TOKEN"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN, session=AiohttpSession())
dp = Dispatcher()

init_db()  # Инициализация базы данных

@dp.message(CommandStart())
async def start(message: types.Message):
    register_user(message.chat.id)
    await message.answer("👋 Добро пожаловать! Вы получили 10 🍌 бананов.\n\nНапишите /balance чтобы узнать баланс или /buy чтобы пополнить.")

@dp.message(Command("balance"))
async def balance(message: types.Message):
    register_user(message.chat.id)
    balance = get_balance(message.chat.id)
    await message.answer(f"🍌 Ваш баланс: {balance} бананов")

@dp.message(Command("buy"))
async def buy(message: types.Message):
    register_user(message.chat.id)

    args = message.text.split()
    if len(args) == 2 and args[1].isdigit():
        stars = int(args[1])
        bananas = stars * 2
        prices = [LabeledPrice(label=f"{stars} звёзд = {bananas} бананов", amount=stars * 1)]

        await bot.send_invoice(
            chat_id=message.chat.id,
            title="Пополнение баланса",
            description=f"{stars} звёзд → {bananas} бананов 🍌",
            payload=f"buy_{stars}",
            provider_token=PAYMENTS_PROVIDER_TOKEN,
            currency="XTR",
            prices=prices,
            start_parameter="buy-balance"
        )
    else:
        # Предложить варианты на выбор
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="10 звёзд", callback_data="buy_10"),
             InlineKeyboardButton(text="50 звёзд", callback_data="buy_50")],
            [InlineKeyboardButton(text="100 звёзд", callback_data="buy_100")],
            [InlineKeyboardButton(text="300 звёзд", callback_data="buy_300")],
            [InlineKeyboardButton(text="500 звёзд", callback_data="buy_500")]
        ])
        await message.answer("💫 Выберите количество звёзд для оплаты:", reply_markup=keyboard)

@dp.callback_query(F.data.startswith("buy_"))
async def handle_buy_callback(callback: types.CallbackQuery):
    stars = int(callback.data.split("_")[1])
    bananas = stars * 2
    prices = [LabeledPrice(label=f"{stars} звёзд = {bananas} бананов", amount=stars * 1)]

    await bot.send_invoice(
        chat_id=callback.from_user.id,
        title="Пополнение баланса",
        description=f"{stars} звёзд → {bananas} бананов 🍌",
        payload=f"buy_{stars}",
        provider_token=PAYMENTS_PROVIDER_TOKEN,
        currency="XTR",
        prices=prices,
        start_parameter="buy-balance"
    )
    await callback.answer()

@dp.pre_checkout_query()
async def pre_checkout(pre_checkout_q: types.PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_checkout_q.id, ok=True)

@dp.message(F.content_type == ContentType.SUCCESSFUL_PAYMENT)
async def payment_success(message: types.Message):
    payload = message.successful_payment.invoice_payload
    if payload.startswith("buy_"):
        stars = int(payload.split("_")[1])
        bananas = stars * 2
        update_balance(message.chat.id, bananas)
        await message.answer(f"✅ Платёж за {stars} звёзд получен!\n🍌 Вам начислено {bananas} бананов.\n\nВаш новый баланс: {get_balance(message.chat.id)} бананов")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
