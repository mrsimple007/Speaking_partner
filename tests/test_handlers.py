"""Handler-level tests. Telegram and Supabase are fully mocked."""
import asyncio
import importlib
import re
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from telegram.error import Forbidden

from bot import db
from bot.bans import banned_cache
from bot.queue_manager import MatchingEngine
from tests.conftest import run

SENDER, PARTNER = 111, 222


@pytest.fixture
def fresh_engine(monkeypatch):
    eng = MatchingEngine()
    for mod in ("bot.handlers.chat", "bot.handlers.matching", "bot.handlers.admin"):
        monkeypatch.setattr(f"{mod}.engine", eng)
    return eng


@pytest.fixture
def fake_db(monkeypatch):
    users = {
        SENDER: {"id": 1, "telegram_id": SENDER, "ui_language": "en"},
        PARTNER: {"id": 2, "telegram_id": PARTNER, "ui_language": "uz"},
    }
    mocks = {
        "get_user_by_telegram_id_async": AsyncMock(side_effect=lambda tid: users.get(tid)),
        "set_status_async": AsyncMock(),
        "end_match_async": AsyncMock(),
        "log_message_async": AsyncMock(),
        "touch_last_active_async": AsyncMock(),
        "delete_user_async": AsyncMock(),
        "update_user_async": AsyncMock(return_value={"id": 9}),
        "get_admin_stats_async": AsyncMock(return_value={"total_users": 3}),
        "get_confirmed_payment_totals_async": AsyncMock(return_value={}),
    }
    for name, m in mocks.items():
        monkeypatch.setattr(db, name, m)
    return SimpleNamespace(**mocks)


def _text_update(user_id, text="hello"):
    msg = SimpleNamespace(
        text=text, reply_text=AsyncMock(), photo=None, caption=None, sticker=None,
        voice=None, video=None, audio=None, document=None, video_note=None,
    )
    return SimpleNamespace(effective_user=SimpleNamespace(id=user_id), message=msg)


def _context(send_side_effect=None):
    bot = SimpleNamespace(
        send_message=AsyncMock(side_effect=send_side_effect),
        send_chat_action=AsyncMock(),
    )
    app = SimpleNamespace(create_task=MagicMock(side_effect=lambda coro: coro.close()))
    return SimpleNamespace(bot=bot, application=app, user_data={}, args=[])


# ---------------------------------------------------------------- relay
def test_relay_delivers_to_partner(fresh_engine, fake_db):
    from bot.handlers.chat import relay_message
    run(fresh_engine.start_chat(SENDER, PARTNER, 77))
    ctx = _context()
    run(relay_message(_text_update(SENDER), ctx))
    ctx.bot.send_message.assert_awaited_once()
    assert ctx.bot.send_message.await_args.kwargs["chat_id"] == PARTNER
    assert fresh_engine.is_in_chat(SENDER)


def test_relay_closes_chat_when_partner_blocked_bot(fresh_engine, fake_db):
    from bot.handlers.chat import relay_message
    run(fresh_engine.start_chat(SENDER, PARTNER, 77))
    ctx = _context(send_side_effect=Forbidden("bot was blocked by the user"))
    upd = _text_update(SENDER)

    run(relay_message(upd, ctx))

    assert not fresh_engine.is_in_chat(SENDER)
    assert not fresh_engine.is_in_chat(PARTNER)
    fake_db.end_match_async.assert_awaited_once_with(77, "disconnect")
    statuses = {c.args for c in fake_db.set_status_async.await_args_list}
    assert statuses == {(SENDER, "idle"), (PARTNER, "idle")}
    assert "wasn't delivered" in upd.message.reply_text.await_args.args[0]


def test_relay_other_errors_keep_chat_open(fresh_engine, fake_db):
    from bot.handlers.chat import relay_message
    run(fresh_engine.start_chat(SENDER, PARTNER, 77))
    ctx = _context(send_side_effect=RuntimeError("network blip"))
    run(relay_message(_text_update(SENDER), ctx))
    assert fresh_engine.is_in_chat(SENDER)
    fake_db.end_match_async.assert_not_awaited()


# ------------------------------------------------------------- greeting
def test_notify_match_does_not_block_on_greeting(monkeypatch, fake_db):
    from bot.handlers import matching
    monkeypatch.setattr(db, "get_user_interests_async", AsyncMock(return_value=[]))
    ctx = _context()
    recipient = {"telegram_id": SENDER, "ui_language": "en"}
    partner = {"id": 2, "telegram_id": PARTNER, "learning_language": "en", "level": "B1"}

    async def go():
        await asyncio.wait_for(matching._notify_match(ctx, recipient, partner), timeout=1)

    run(go())  # used to sleep 5-6 s inline
    ctx.application.create_task.assert_called_once()


def test_delayed_greeting_skipped_if_chat_ended(fresh_engine, monkeypatch):
    from bot.handlers import matching
    monkeypatch.setattr(matching.asyncio, "sleep", AsyncMock())
    ctx = _context()
    run(matching._send_delayed_greeting(ctx, SENDER, PARTNER))  # no chat
    ctx.bot.send_message.assert_not_awaited()

    run(fresh_engine.start_chat(SENDER, PARTNER, 1))
    run(matching._send_delayed_greeting(ctx, SENDER, PARTNER))
    ctx.bot.send_message.assert_awaited_once()


# ---------------------------------------------------------------- admin
def _admin_update():
    return SimpleNamespace(
        effective_user=SimpleNamespace(id=1000),
        effective_chat=SimpleNamespace(id=1000),
        message=SimpleNamespace(reply_text=AsyncMock()),
    )


def test_admin_stats_reports_confirmed_payments_per_currency(fresh_engine, fake_db):
    from bot.handlers.admin import admin_command
    fake_db.get_confirmed_payment_totals_async.return_value = {
        "UZS": {"count": 2, "amount": 80000.0},
        "XTR": {"count": 1, "amount": 150.0},
    }
    upd = _admin_update()
    run(admin_command(upd, _context()))
    text = upd.message.reply_text.await_args.args[0]
    assert "UZS: 2 payments, 80,000" in text
    assert "XTR: 1 payments, 150" in text


def test_admin_ban_rejects_bad_id(fresh_engine, fake_db):
    from bot.handlers.admin import admin_command
    upd, ctx = _admin_update(), _context()
    ctx.args = ["ban", "abc"]
    run(admin_command(upd, ctx))
    assert "Usage" in upd.message.reply_text.await_args.args[0]
    fake_db.update_user_async.assert_not_awaited()


def test_admin_ban_updates_cache_and_kicks_from_chat(fresh_engine, fake_db):
    from bot.handlers.admin import admin_command
    run(fresh_engine.start_chat(SENDER, PARTNER, 5))
    upd, ctx = _admin_update(), _context()
    ctx.args = ["ban", str(SENDER)]
    try:
        run(admin_command(upd, ctx))
        assert banned_cache.is_banned(SENDER)
        assert not fresh_engine.is_in_chat(PARTNER)
        assert ctx.bot.send_message.await_args.kwargs["chat_id"] == PARTNER

        ctx.args = ["unban", str(SENDER)]
        run(admin_command(upd, ctx))
        assert not banned_cache.is_banned(SENDER)
    finally:
        banned_cache.replace([])


def test_admin_ban_unknown_user(fresh_engine, fake_db):
    from bot.handlers.admin import admin_command
    fake_db.update_user_async.return_value = None
    upd, ctx = _admin_update(), _context()
    ctx.args = ["ban", "999"]
    run(admin_command(upd, ctx))
    assert not banned_cache.is_banned(999)
    assert "No user" in upd.message.reply_text.await_args.args[0]


# --------------------------------------------------------------- delete
def _delete_update():
    q = SimpleNamespace(answer=AsyncMock(), edit_message_text=AsyncMock())
    return SimpleNamespace(effective_user=SimpleNamespace(id=SENDER), callback_query=q)


def test_delete_account_success(fresh_engine, fake_db, monkeypatch):
    from bot.handlers import settings
    upd, ctx = _delete_update(), _context()
    ctx.user_data["x"] = 1
    run(settings.confirm_delete(upd, ctx))
    fake_db.delete_user_async.assert_awaited_once_with(SENDER)
    assert ctx.user_data == {}
    assert "deleted" in upd.callback_query.edit_message_text.await_args.args[0]


def test_delete_account_failure_is_reported(fresh_engine, fake_db):
    from bot.handlers import settings
    fake_db.delete_user_async.side_effect = Exception("violates foreign key constraint")
    upd = _delete_update()
    run(settings.confirm_delete(upd, _context()))
    assert "Couldn't delete" in upd.callback_query.edit_message_text.await_args.args[0]


# ------------------------------------------------------ interests / config
def test_onboarding_interest_codes_exist_in_db_seed():
    from bot.handlers.onboarding import INTEREST_CODES, _random_interests
    schema = Path(__file__).resolve().parent.parent.joinpath("sql/supabase_schema.sql").read_text()
    seed = set(re.findall(r"\('([a-z_]+)','", schema))
    assert set(INTEREST_CODES) <= seed
    for _ in range(50):
        assert _random_interests() <= seed


def test_notification_admins_fall_back_to_admin_ids(monkeypatch):
    import bot.config as config
    monkeypatch.setenv("NOTIFICATION_ADMIN_IDS", "")
    monkeypatch.setenv("ADMIN_IDS", "1, 2")
    assert importlib.reload(config).NOTIFICATION_ADMIN_IDS == [1, 2]
    monkeypatch.setenv("NOTIFICATION_ADMIN_IDS", "7")
    assert importlib.reload(config).NOTIFICATION_ADMIN_IDS == [7]
    monkeypatch.setenv("ADMIN_IDS", "1000")
    monkeypatch.setenv("NOTIFICATION_ADMIN_IDS", "")
    importlib.reload(config)


def test_confirmed_payment_totals_grouped_by_currency(monkeypatch):
    rows = [
        {"amount": 30000, "currency": "UZS"},
        {"amount": "50000", "currency": "UZS"},
        {"amount": 150, "currency": "XTR"},
    ]
    monkeypatch.setattr(db, "_select_all", lambda _builder: rows)
    assert db.get_confirmed_payment_totals() == {
        "UZS": {"count": 2, "amount": 80000.0},
        "XTR": {"count": 1, "amount": 150.0},
    }


def test_select_all_pages_past_1000():
    pages = [[{"i": i} for i in range(1000)], [{"i": 1000}]]
    calls = []

    def builder():
        q = MagicMock()
        def _range(a, b):
            calls.append((a, b))
            r = MagicMock()
            r.execute.return_value = SimpleNamespace(data=pages[len(calls) - 1])
            return r
        q.range.side_effect = _range
        return q

    assert len(db._select_all(builder)) == 1001
    assert calls == [(0, 999), (1000, 1999)]
