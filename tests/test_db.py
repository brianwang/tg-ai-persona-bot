from demo_bot import db


async def test_grant_purchase_is_idempotent(session):
    user = await db.get_or_create_user(session, telegram_id=1001)

    assert await db.grant_purchase(session, user.id, "charge-1", stars=100, days=7) is True
    assert await db.grant_purchase(session, user.id, "charge-1", stars=100, days=7) is False

    assert await db.count_purchases(session) == 1
    assert await db.active_until(session, user.id) is not None


async def test_free_quota_stops_at_limit(session):
    user = await db.get_or_create_user(session, telegram_id=1002)

    assert await db.consume_free_message(session, user.id, limit=2) is True
    assert await db.consume_free_message(session, user.id, limit=2) is True
    assert await db.consume_free_message(session, user.id, limit=2) is False
    assert await db.free_used_today(session, user.id) == 2


async def test_recent_messages_are_chronological(session):
    user = await db.get_or_create_user(session, telegram_id=1003)
    for index in range(3):
        await db.add_message(session, user.id, "user", f"m{index}")

    rows = await db.recent_messages(session, user.id, limit=2)
    assert [row.content for row in rows] == ["m1", "m2"]
