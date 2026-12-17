"""Object-level access checks on swipe / match-chat callbacks."""
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from bot import db
from bot.bans import banned_cache
from bot.handlers import swipe
from bot.handlers.swipe import match_partner_id
from bot.queue_manager import MatchingEngine, QueueEntry
from tests.conftest import run

# lingo_users.id -> row
ALICE = {"id": 1, "telegram_id": 101, "ui_language": "en", "learning_language": "en", "level": "B1"}
BOB = {"id": 2, "telegram_id": 102, "ui_language": "en", "learning_language": "uz", "level": "A2"}
EVE = {"id": 3, "telegram_id": 103, "ui_language": "en", "learning_language": "ru", "level": "B2"}
USERS = {u["id"]: u for u in (ALICE, BOB, EVE)}
MATCH_AB = {"id": 50, "user1_id": 1, "user2_id": 2}


@pytest.fixture
def env(monkeypatch):
    eng = MatchingEngine()
    monkeypatch.setattr(swipe, "engine", eng)
    by_tid = {u["telegram_id"]: u for u in USERS.values()}
    mocks = SimpleNamespace(
        get_user_by_telegram_id_async=AsyncMock(side_effect=lambda tid: by_tid.get(tid)),
        get_user_by_id_async=AsyncMock(side_effect=lambda uid: USERS.get(uid)),
        get_match_by_id_async=AsyncMock(side_effect=lambda mid: MATCH_AB if mid == 50 else None),
        set_status_async=AsyncMock(),
        record_swipe_async=AsyncMock(),
        has_liked_async=AsyncMock(return_value=True),
        create_swipe_match_async=AsyncMock(return_value={"id": 99}),
        get_user_interests_async=AsyncMock(return_value=[]),
    )
    for name, m in vars(mocks).items():
        monkeypatch.setattr(db, name, m)
    notify = AsyncMock()
    monkeypatch.setattr("bot.handlers.matching._notify_match", notify)
    yield SimpleNamespace(engine=eng, db=mocks, notify=notify)
    banned_cache.replace([])


def _cb(user, data):
    q = SimpleNamespace(
        data=data, answer=AsyncMock(), edit_message_reply_markup=AsyncMock(),
        message=SimpleNamespace(reply_text=AsyncMock()),
    )
    upd = SimpleNamespace(effective_user=SimpleNamespace(id=user["telegram_id"]), callback_query=q, message=None)
    ctx = SimpleNamespace(bot=SimpleNamespace(send_message=AsyncMock()), user_data={})
    return upd, ctx


# ------------------------------------------------------- match_partner_id
def test_partner_id_for_participants():
    assert match_partner_id(MATCH_AB, 1) == 2
    assert match_partner_id(MATCH_AB, 2) == 1


def test_partner_id_rejects_outsider_and_bad_rows():
    assert match_partner_id(MATCH_AB, 3) is None
    assert match_partner_id(None, 1) is None
    assert match_partner_id({"user1_id": 1, "user2_id": 1}, 1) is None


# ------------------------------------------------------- start_match_chat
def test_participant_can_start_chat(env):
    upd, ctx = _cb(ALICE, "matchchat:start:50")
    run(swipe.start_match_chat(upd, ctx))
    chat = env.engine.get_chat(ALICE["telegram_id"])
    assert chat["partner_id"] == BOB["telegram_id"]
    assert chat["source"] == "swipe"
    assert env.notify.await_count == 2


def test_outsider_cannot_start_chat_with_forged_match_id(env):
    upd, ctx = _cb(EVE, "matchchat:start:50")
    run(swipe.start_match_chat(upd, ctx))
    assert not env.engine.is_in_chat(EVE["telegram_id"])
    assert not env.engine.is_in_chat(ALICE["telegram_id"])
    assert not env.engine.is_in_chat(BOB["telegram_id"])
    env.notify.assert_not_awaited()
    assert "wasn't found" in upd.callback_query.message.reply_text.await_args.args[0]


def test_unknown_match_id(env):
    upd, ctx = _cb(ALICE, "matchchat:start:12345")
    run(swipe.start_match_chat(upd, ctx))
    assert not env.engine.is_in_chat(ALICE["telegram_id"])


def test_cannot_pull_searching_partner_into_chat(env):
    run(env.engine.add_to_queue(QueueEntry(
        telegram_id=BOB["telegram_id"], native_language="uz", learning_language="en",
        level="A2", gender="male", interests=set(), premium=False,
    )))
    upd, ctx = _cb(ALICE, "matchchat:start:50")
    run(swipe.start_match_chat(upd, ctx))
    assert not env.engine.is_in_chat(ALICE["telegram_id"])
    assert env.engine.is_in_queue(BOB["telegram_id"])
    assert "another chat" in upd.callback_query.message.reply_text.await_args.args[0]


def test_cannot_start_chat_with_banned_partner(env):
    banned_cache.add(BOB["telegram_id"])
    upd, ctx = _cb(ALICE, "matchchat:start:50")
    run(swipe.start_match_chat(upd, ctx))
    assert not env.engine.is_in_chat(ALICE["telegram_id"])


def test_partner_busy_existing_chat_not_overwritten(env):
    run(env.engine.start_chat(BOB["telegram_id"], EVE["telegram_id"], 7))
    upd, ctx = _cb(ALICE, "matchchat:start:50")
    run(swipe.start_match_chat(upd, ctx))
    assert env.engine.get_chat(BOB["telegram_id"])["partner_id"] == EVE["telegram_id"]
    assert not env.engine.is_in_chat(ALICE["telegram_id"])


# ------------------------------------------------------------ handle_swipe
def test_self_like_is_rejected(env):
    upd, ctx = _cb(ALICE, f"swipe:like:{ALICE['id']}:incoming")
    run(swipe.handle_swipe(upd, ctx))
    env.db.record_swipe_async.assert_not_awaited()
    env.db.create_swipe_match_async.assert_not_awaited()


def test_swipe_on_unknown_user_is_rejected(env):
    upd, ctx = _cb(ALICE, "swipe:like:9999:incoming")
    run(swipe.handle_swipe(upd, ctx))
    env.db.record_swipe_async.assert_not_awaited()


def test_mutual_like_still_matches(env):
    upd, ctx = _cb(ALICE, f"swipe:like:{BOB['id']}:incoming")
    run(swipe.handle_swipe(upd, ctx))
    env.db.record_swipe_async.assert_awaited_once_with(ALICE["id"], BOB["id"], "like")
    env.db.create_swipe_match_async.assert_awaited_once_with(ALICE["id"], BOB["id"])


# ------------------------------------------------------------- engine
def test_try_start_chat_is_all_or_nothing():
    eng = MatchingEngine()
    assert run(eng.try_start_chat(1, 2, 10, source="swipe"))
    assert not run(eng.try_start_chat(3, 2, 11, source="swipe"))
    assert not eng.is_in_chat(3)
    assert eng.get_chat(2)["partner_id"] == 1
