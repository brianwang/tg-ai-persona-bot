from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def persona_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Coach Alex", callback_data="persona:coach")],
            [InlineKeyboardButton(text="Support Sam", callback_data="persona:support")],
        ]
    )


def subscribe_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="7-day pass · 100 Stars", callback_data="buy:weekly")]
        ]
    )
