import os
import asyncio
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.types import LabeledPrice, PreCheckoutQuery

BOT_TOKEN = os.environ.get("BOT_TOKEN")
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

async def handle_home(request):
    return web.Response(text="VORTEX Bot is running!")

async def create_invoice(request):
    data = await request.json()
    user_id = data.get("user_id")
    amount = int(data.get("amount", 50))

    link = await bot.create_invoice_link(
        title=f"Пополнение на {amount} Stars",
        description=f"Покупка {amount} игровых звёзд в VORTEX",
        payload=f"topup_{user_id}_{amount}",
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice(label=f"{amount} Stars", amount=amount)]
    )
    return web.json_response(
        {"invoice_link": link},
        headers={"Access-Control-Allow-Origin": "*"}
    )

async def handle_options(request):
    return web.Response(headers={
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type"
    })

@dp.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery):
    await query.answer(ok=True)

async def main():
    app = web.Application()
    app.router.add_get("/", handle_home)
    app.router.add_post("/create-invoice", create_invoice)
    app.router.add_options("/create-invoice", handle_options)

    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
