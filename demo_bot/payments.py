from aiogram import F, Router
from aiogram.types import (
    CallbackQuery,
    LabeledPrice,
    Message,
    PreCheckoutQuery,
)

from demo_bot import db

router = Router()

PRODUCTS: dict[str, dict] = {
    "weekly": {"title": "7-day unlimited pass", "stars": 100, "days": 7},
}


@router.callback_query(F.data.startswith("buy:"))
async def on_buy(callback: CallbackQuery, session) -> None:
    product_id = callback.data.split(":", 1)[1]
    product = PRODUCTS.get(product_id)
    if product is None:
        await callback.answer("Unknown product.", show_alert=True)
        return

    link = await callback.bot.create_invoice_link(
        title=product["title"],
        description="Unlimited messages for 7 days.",
        payload=product_id,
        currency="XTR",
        prices=[LabeledPrice(label=product["title"], amount=product["stars"])],
    )
    await callback.message.answer(f"Complete payment here: {link}")
    await callback.answer()


@router.pre_checkout_query()
async def on_pre_checkout(query: PreCheckoutQuery) -> None:
    if query.invoice_payload in PRODUCTS:
        await query.answer(ok=True)
    else:
        await query.answer(ok=False, error_message="Unknown product.")


@router.message(F.successful_payment)
async def on_successful_payment(message: Message, session) -> None:
    payment = message.successful_payment
    product = PRODUCTS.get(payment.invoice_payload)
    if product is None:
        await message.answer("Payment received, but the product is unknown. Contact support.")
        return

    user = await db.get_or_create_user(session, message.from_user.id)
    granted = await db.grant_purchase(
        session,
        user_id=user.id,
        charge_id=payment.telegram_payment_charge_id,
        stars=payment.total_amount,
        days=product["days"],
    )
    if granted:
        await message.answer("Payment received — unlimited messages for 7 days.")
    else:
        await message.answer("This payment was already applied.")
