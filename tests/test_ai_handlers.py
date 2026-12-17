"""AI chat, topic cards, AI offer, weekly stats and club broadcast handlers.
Telegram, Supabase and Gemini are mocked."""
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from telegram.ext import ApplicationHandlerStop

from bot import config, db, gemini
from bot.ai_partner import AISession, ai_sessions
from bot.handlers import ai_chat
from bot.queue_manager import MatchingEngine, QueueEntry
from tests.conftest import run

TID, PARTNER_TID = 501, 502
USER = {"id": 51, "telegram_id": TID, "ui_language": "en", "learning_language": "en",
        "native_language": "uz", "level": "B1", "premium": False}
PARTNER = {"id": 52, "telegram_id": PARTNER_TID, "ui_language": "ru", "learning_language": "uz",
           "native_language": "en", "level": "A2"}


@pytest.fixture
def env(monkeypatch):
    eng = MatchingEngine()
    for mod in ("bot.handlers.ai_chat", "bot.handlers.matching", "bot.handlers.chat"):
        monkeypatch.setattr(f"{mod}.engine", eng)
    users = {TID: dict(USER), PARTNER_TID: dict(PARTNER)}
    mocks = SimpleNamespace(
        get_user_by_telegram_id_async=AsyncMock(side_effect=lambda tid: users.get(tid)),
        set_status_async=AsyncMock(),
        get_ai_usage_async=AsyncMock(return_value=0),
        increment_ai_usage_async=AsyncMock(return_value=1),
    )
    for name, m in vars(mocks).items():
        monkeypatch.setattr(db, name, m)
    monkeypatch.setattr(config, "AI_ENABLED", True)
    monkeypatch.setattr(config, "AI_FREE_DAILY_MESSAGES", 15)
    monkeypatch.setattr("bot.handlers.subscribe.ensure_subscribed", AsyncMock(return_value=True))
    gen = AsyncMock(return_value="Hi! How was your day?")
    monkeypatch.setattr(gemini, "generate", gen)

    tasks = []
    bot = SimpleNamespace(send_message=AsyncMock(), send_chat_action=AsyncMock(), send_photo=AsyncMock())
    app = SimpleNamespace(create_task=MagicMock(side_effect=tasks.append))
    ctx = SimpleNamespace(bot=bot, application=app, bot_data={}, user_data={}, args=[])

    def drain():
        while tasks:
            run(tasks.pop(0))

    yield SimpleNamespace(engine=eng, db=mocks, gen=gen, ctx=ctx, drain=drain, users=users)
    for tid in (TID, PARTNER_TID):
        ai_sessions.end(tid)


def _cb(data, tid=TID):
    q = SimpleNamespace(
        data=data, answer=AsyncMock(), edit_message_reply_markup=AsyncMock(),
        message=SimpleNamespace(reply_text=AsyncMock()),
    )
    return SimpleNamespace(effective_user=SimpleNamespace(id=tid), callback_query=q, message=None)


def _msg(text=None, tid=TID):
    m = SimpleNamespace(text=text, reply_text=AsyncMock())
    return SimpleNamespace(effective_user=SimpleNamespace(id=tid), message=m, callback_query=None)


def _sent_texts(ctx):
    return [c.kwargs["text"] for c in ctx.bot.send_message.await_args_list]


# --------------------------------------------------------------- ai_start
def test_ai_start_disabled(env, monkeypatch):
    monkeypatch.setattr(config, "AI_ENABLED", False)
    upd = _cb("ai:start")
    run(ai_chat.ai_start(upd, env.ctx))
    assert upd.callback_query.answer.await_args.kwargs["show_alert"] is True
    assert not ai_sessions.has(TID)


def test_ai_start_leaves_queue_and_opens_with_ai_message(env):
    run(env.engine.add_to_queue(QueueEntry(TID, "uz", "en", "B1", "male", set(), False)))
    env.ctx.bot_data["waiting_messages"] = {TID: 1}
    upd = _cb("ai:start")
    run(ai_chat.ai_start(upd, env.ctx))

    assert ai_sessions.has(TID)
    assert not env.engine.is_in_queue(TID)
    assert TID not in env.ctx.bot_data["waiting_messages"]
    env.db.set_status_async.assert_awaited_with(TID, "ai_chat")
    intro = upd.callback_query.message.reply_text.await_args.args[0]
    assert "AI practice started" in intro and "Free AI messages left today: 15" in intro

    env.drain()  # opening message
    assert _sent_texts(env.ctx) == ["🤖 Hi! How was your day?"]
    env.db.increment_ai_usage_async.assert_not_awaited()  # opening is free


def test_ai_start_blocked_when_daily_limit_used(env):
    env.db.get_ai_usage_async.return_value = 15
    upd = _cb("ai:start")
    run(ai_chat.ai_start(upd, env.ctx))
    assert not ai_sessions.has(TID)
    assert "used all 15 free AI messages" in upd.callback_query.message.reply_text.await_args.args[0]


def test_ai_start_premium_unlimited(env):
    env.users[TID]["premium"] = True
    env.users[TID]["premium_until"] = None
    env.db.get_ai_usage_async.return_value = 999
    upd = _cb("ai:start")
    run(ai_chat.ai_start(upd, env.ctx))
    assert ai_sessions.get(TID).premium
    assert "unlimited" in upd.callback_query.message.reply_text.await_args.args[0]


def test_ai_start_refused_during_human_chat(env):
    run(env.engine.start_chat(TID, PARTNER_TID, 1))
    upd = _cb("ai:start")
    run(ai_chat.ai_start(upd, env.ctx))
    assert not ai_sessions.has(TID)


def test_opening_falls_back_to_topic_card(env):
    env.gen.side_effect = gemini.GeminiError("down")
    run(ai_chat.ai_start(_cb("ai:start"), env.ctx))
    env.drain()
    assert "Topic card" in _sent_texts(env.ctx)[-1]
    assert ai_sessions.get(TID).history == []


# --------------------------------------------------------------- messages
def _start_session(premium=False):
    return ai_sessions.start(AISession(TID, USER["id"], "en", "uz", "B1", "en", premium))


def test_relay_guard_routes_to_ai(env):
    from bot.handlers.chat import relay_priority_guard
    _start_session()
    with pytest.raises(ApplicationHandlerStop):
        run(relay_priority_guard(_msg("I goed to school"), env.ctx))
    env.drain()
    env.gen.assert_awaited_once()
    assert env.gen.await_args.args[1][-1] == ("user", "I goed to school")
    env.db.increment_ai_usage_async.assert_awaited_once()
    assert _sent_texts(env.ctx) == ["🤖 Hi! How was your day?"]


def test_ai_reply_warns_when_few_free_messages_left(env):
    _start_session()
    env.db.get_ai_usage_async.return_value = 12
    env.db.increment_ai_usage_async.return_value = 13
    run(ai_chat.handle_ai_message(_msg("hello"), env.ctx))
    env.drain()
    assert "Free AI messages left today: 2" in _sent_texts(env.ctx)[-1]


def test_ai_reply_limit_reached_does_not_call_gemini(env):
    _start_session()
    env.db.get_ai_usage_async.return_value = 15
    run(ai_chat.handle_ai_message(_msg("hello"), env.ctx))
    env.drain()
    env.gen.assert_not_awaited()
    assert "used all 15" in _sent_texts(env.ctx)[-1]


def test_ai_reply_gemini_error_keeps_history_clean(env):
    s = _start_session()
    env.gen.side_effect = gemini.GeminiError("x")
    run(ai_chat.handle_ai_message(_msg("hello"), env.ctx))
    env.drain()
    assert s.history == []
    env.db.increment_ai_usage_async.assert_not_awaited()
    assert "didn't answer" in _sent_texts(env.ctx)[-1]


def test_ai_rejects_non_text_and_long_messages(env):
    _start_session()
    upd = _msg(None)
    run(ai_chat.handle_ai_message(upd, env.ctx))
    assert "text only" in upd.message.reply_text.await_args.args[0]
    upd = _msg("x" * 801)
    run(ai_chat.handle_ai_message(upd, env.ctx))
    assert "800" in upd.message.reply_text.await_args.args[0]
    env.ctx.application.create_task.assert_not_called()


def test_reply_dropped_if_session_ended_meanwhile(env):
    _start_session()
    run(ai_chat.handle_ai_message(_msg("hello"), env.ctx))
    ai_sessions.end(TID)
    env.drain()
    env.gen.assert_not_awaited()


def test_ai_end_and_stop_command(env):
    s = _start_session()
    s.messages_sent = 4
    upd = _cb("ai:end")
    run(ai_chat.ai_end(upd, env.ctx))
    assert not ai_sessions.has(TID)
    assert "sent 4 messages" in upd.callback_query.message.reply_text.await_args.args[0]

    from bot.handlers.chat import stop_command
    _start_session()
    upd = _msg("/stop")
    run(stop_command(upd, env.ctx))
    assert not ai_sessions.has(TID)
    assert "AI practice finished" in upd.message.reply_text.await_args.args[0]


def test_idle_sessions_closed(env):
    s = _start_session()
    s.last_active = 0
    assert run(ai_chat.close_idle_ai_sessions(env.ctx)) == 1
    assert not ai_sessions.has(TID)
    assert "closed after 30 minutes" in _sent_texts(env.ctx)[-1]


# ----------------------------------------------------------------- topics
def test_topic_outside_chat(env):
    upd = _cb("topic:new")
    run(ai_chat.topic_new(upd, env.ctx))
    assert upd.callback_query.answer.await_args.kwargs["show_alert"] is True


def test_topic_in_human_chat_goes_to_both_with_cooldown(env, monkeypatch):
    monkeypatch.setattr(ai_chat, "generate_topic", AsyncMock(return_value=("Food\n1. Q?", True)))
    run(env.engine.start_chat(TID, PARTNER_TID, 1))
    run(ai_chat.topic_new(_cb("topic:new"), env.ctx))
    env.drain()
    sent = {c.kwargs["chat_id"]: c.kwargs["text"] for c in env.ctx.bot.send_message.await_args_list}
    assert "Topic card" in sent[TID] and "Food" in sent[TID]
    assert "Партнёр предложил тему" in sent[PARTNER_TID]

    again = _cb("topic:new", tid=PARTNER_TID)  # same chat, within cooldown
    run(ai_chat.topic_new(again, env.ctx))
    assert "несколько секунд" in again.callback_query.answer.await_args.args[0]  # partner UI is ru


def test_topic_in_ai_chat_sends_card_then_ai_question(env, monkeypatch):
    monkeypatch.setattr(ai_chat, "generate_topic", AsyncMock(return_value=("Travel\n1. Q?", True)))
    s = _start_session()
    run(ai_chat.topic_new(_cb("topic:new"), env.ctx))
    env.drain()
    texts = _sent_texts(env.ctx)
    assert "Travel" in texts[0] and texts[1].startswith("🤖 ")
    assert s.recent_topics == ["Travel"]


# --------------------------------------------------------------- AI offer
def test_queue_tick_offers_ai_once(env, monkeypatch):
    from bot.handlers import matching
    monkeypatch.setattr(config, "AI_OFFER_AFTER_SECONDS", 30)
    entry = QueueEntry(TID, "uz", "en", "B1", "male", set(), False, ui_language="en")
    entry.joined_at -= 31
    run(env.engine.add_to_queue(entry))
    run(matching.queue_matchmaking_tick(env.ctx))
    run(matching.queue_matchmaking_tick(env.ctx))
    assert env.ctx.bot.send_message.await_count == 1
    assert "Practise" in str(env.ctx.bot.send_message.await_args.kwargs["reply_markup"])
    assert env.engine.is_in_queue(TID)  # still searching until they tap


def test_no_random_fallback_pairing_when_ai_enabled(env):
    from bot.handlers import matching
    a = QueueEntry(TID, "uz", "en", "B1", "male", set(), False)
    b = QueueEntry(PARTNER_TID, "ru", "de", "B1", "male", set(), False)  # incompatible
    a.joined_at -= 60
    b.joined_at -= 60
    run(env.engine.add_to_queue(a))
    run(env.engine.add_to_queue(b))
    run(matching.queue_matchmaking_tick(env.ctx))
    assert env.engine.is_in_queue(TID) and env.engine.is_in_queue(PARTNER_TID)


# ------------------------------------------------------------ weekly stats
def test_weekly_job_sends_only_active_users(env, monkeypatch):
    from bot.handlers import stats as stats_handler
    monkeypatch.setattr(db, "get_weekly_stats_recipients_async", AsyncMock(return_value=[
        {"id": 51, "telegram_id": TID, "ui_language": "ru"},
        {"id": 52, "telegram_id": PARTNER_TID, "ui_language": "en"},
    ]))
    monkeypatch.setattr(db, "get_matches_since_async", AsyncMock(return_value=[]))
    monkeypatch.setattr(db, "get_message_senders_since_async", AsyncMock(return_value=[51, 51]))
    monkeypatch.setattr(db, "get_ai_usage_since_async", AsyncMock(return_value=[]))
    monkeypatch.setattr(stats_handler, "SEND_DELAY_SECONDS", 0)
    result = run(stats_handler.weekly_stats_job(env.ctx))
    assert result == {"sent": 1, "failed": 0, "skipped": 1}
    call = env.ctx.bot.send_photo.await_args
    assert call.kwargs["chat_id"] == TID and "Сообщений: 2" in call.kwargs["caption"]


def test_stats_command_empty_week(env, monkeypatch):
    from bot.handlers import stats as stats_handler
    for name in ("get_matches_since_async", "get_message_senders_since_async", "get_ai_usage_since_async"):
        monkeypatch.setattr(db, name, AsyncMock(return_value=[]))
    upd = _msg("/stats")
    run(stats_handler.stats_command(upd, env.ctx))
    assert "No practice yet" in upd.message.reply_text.await_args.args[0]


# ---------------------------------------------------------- club broadcast
def test_community_broadcast(env, monkeypatch):
    from bot.handlers import broadcast
    monkeypatch.setattr(config, "COMMUNITY_GROUP_URL", "https://t.me/example_group")
    monkeypatch.setattr(config, "ADMIN_IDS", [TID])
    monkeypatch.setattr(broadcast, "SEND_DELAY_SECONDS", 0)
    monkeypatch.setattr(db, "get_onboarded_users_for_broadcast_async",
                        AsyncMock(return_value=[USER, PARTNER]))
    upd = _cb("broadcast:community")
    upd.callback_query.edit_message_text = AsyncMock()
    run(broadcast.broadcast_choice_handler(upd, env.ctx))
    env.drain()
    texts = _sent_texts(env.ctx)
    assert any("Speaking Club" in x for x in texts)
    assert any("разговорный клуб" in x for x in texts)
    assert "Sent: 2" in texts[-1]
