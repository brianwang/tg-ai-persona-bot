from datetime import date

from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, Message
from sqlalchemy import delete

from demo_bot import db
from demo_bot.keyboards import persona_keyboard, subscribe_keyboard
from demo_bot.personas import PERSONAS

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message, session, settings) -> None:
    await db.get_or_create_user(session, message.from_user.id)
    name = message.from_user.first_name or "there"
    await message.answer(
        f"Hi {name} — pick a persona to start:",
        reply_markup=persona_keyboard(),
    )


@router.callback_query(F.data.startswith("persona:"))
async def on_persona(callback: CallbackQuery, session) -> None:
    persona_id = callback.data.split(":", 1)[1]
    persona = PERSONAS.get(persona_id)
    if persona is None:
        await callback.answer("Unknown persona.", show_alert=True)
        return
    user = await db.get_or_create_user(session, callback.from_user.id)
    user.persona = persona_id
    await session.commit()
    await callback.message.edit_text(
        f"You are chatting with <b>{persona.name}</b> — {persona.tagline}.\n"
        "Send a message to start. /status to check your limit."
    )
    await callback.answer()


@router.message(Command("status"))
async def cmd_status(message: Message, session, settings) -> None:
    user = await db.get_or_create_user(session, message.from_user.id)
    until = await db.active_until(session, user.id)
    if until is not None:
        await message.answer(f"Paid pass active until {until:%Y-%m-%d %H:%M} UTC.")
        return
    used = await db.free_used_today(session, user.id)
    left = max(0, settings.free_messages_per_day - used)
    await message.answer(
        f"Free messages left today: <b>{left}</b>.\n/subscribe for unlimited messages."
    )


@router.message(Command("reset"))
async def cmd_reset(message: Message, session) -> None:
    user = await db.get_or_create_user(session, message.from_user.id)
    await session.execute(delete(db.Message).where(db.Message.user_id == user.id))
    await session.commit()
    await message.answer("Memory cleared.")


@router.message(Command("subscribe"))
async def cmd_subscribe(message: Message) -> None:
    await message.answer(
        "Unlimited messages for 7 days — 100 Stars.",
        reply_markup=subscribe_keyboard(),
    )


@router.message(Command("grant"))
async def cmd_grant(
    message: Message, command: CommandObject, session, settings
) -> None:
    if message.from_user.id not in settings.admins:
        await message.answer("Admin only.")
        return
    parts = (command.args or "").split()
    if len(parts) != 2:
        await message.answer("Usage: /grant <telegram_id> <days>")
        return
    try:
        telegram_id, days = int(parts[0]), int(parts[1])
    except ValueError:
        await message.answer("Both arguments must be numbers.")
        return
    user = await db.get_or_create_user(session, telegram_id)
    charge_id = f"admin:{telegram_id}:{date.today().isoformat()}:{days}"
    granted = await db.grant_purchase(session, user.id, charge_id, stars=0, days=days)
    await message.answer("Pass granted." if granted else "Already granted today.")


@router.message(F.text)
async def on_chat(message: Message, session, settings, llm) -> None:
    if message.text.startswith("/"):
        return

    user = await db.get_or_create_user(session, message.from_user.id)
    until = await db.active_until(session, user.id)
    if until is None:
        allowed = await db.consume_free_message(
            session, user.id, settings.free_messages_per_day
        )
        if not allowed:
            await message.answer(
                "Daily free limit reached. /subscribe for unlimited messages."
            )
            return

    persona = PERSONAS.get(user.persona or "coach", PERSONAS["coach"])
    history = await db.recent_messages(session, user.id, limit=10)
    messages = [{"role": "system", "content": persona.system}]
    messages.extend({"role": row.role, "content": row.content} for row in history)
    messages.append({"role": "user", "content": message.text})

    await db.add_message(session, user.id, "user", message.text)
    try:
        reply = await llm.chat(messages)
    except Exception:
        await message.answer("The model is unavailable right now. Try again in a moment.")
        return
    await db.add_message(session, user.id, "assistant", reply)
    await message.answer(reply)
