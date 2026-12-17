from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from telegram.ext import ApplicationHandlerStop

from bot.bans import BannedCache, ban_guard, banned_cache
from tests.conftest import run

BANNED = 555
ADMIN = 1000  # from conftest ADMIN_IDS


def _update(user_id, *, callback=False, successful_payment=None, lang="ru"):
    user = SimpleNamespace(id=user_id, language_code=lang)
    message = SimpleNamespace(reply_text=AsyncMock(), successful_payment=successful_payment)
    return SimpleNamespace(
        effective_user=user,
        callback_query=SimpleNamespace(answer=AsyncMock()) if callback else None,
        pre_checkout_query=None,
        message=None if callback else message,
    )


@pytest.fixture(autouse=True)
def _reset_cache():
    banned_cache.replace([BANNED])
    yield
    banned_cache.replace([])


def test_cache_add_remove_replace():
    c = BannedCache()
    c.add(1)
    assert c.is_banned(1) and len(c) == 1
    c.remove(1)
    c.remove(1)  # idempotent
    assert not c.is_banned(1)
    c.replace([2, 3])
    assert c.is_banned(2) and not c.is_banned(1)


def test_banned_message_is_stopped_with_notice():
    upd = _update(BANNED)
    with pytest.raises(ApplicationHandlerStop):
        run(ban_guard(upd, None))
    upd.message.reply_text.assert_awaited_once()
    assert "заблокирован" in upd.message.reply_text.await_args.args[0]


def test_banned_callback_gets_alert():
    upd = _update(BANNED, callback=True)
    with pytest.raises(ApplicationHandlerStop):
        run(ban_guard(upd, None))
    assert upd.callback_query.answer.await_args.kwargs["show_alert"] is True


def test_normal_user_passes():
    upd = _update(42)
    run(ban_guard(upd, None))  # no exception
    upd.message.reply_text.assert_not_awaited()


def test_admin_is_never_blocked():
    banned_cache.add(ADMIN)
    run(ban_guard(_update(ADMIN), None))


def test_successful_payment_from_banned_user_still_processed():
    upd = _update(BANNED, successful_payment=object())
    run(ban_guard(upd, None))
    upd.message.reply_text.assert_not_awaited()
