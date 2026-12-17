"""Pure logic: AI sessions/prompt/limits, Gemini wrapper, topics, stats, cards."""
import io
from datetime import date, datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from PIL import Image

from bot import config, gemini, topics
from bot.ai_partner import (
    AISession, AISessionStore, build_system_prompt, remaining_free_messages, tashkent_today,
)
from bot.cards import render_stats_card, render_welcome_card
from bot.stats import WeeklyStats, compute_all, streak_from_days
from tests.conftest import run


def _session(**kw):
    base = dict(telegram_id=1, user_db_id=10, learning_language="en", native_language="uz",
                level="B1", ui_language="uz", premium=False)
    base.update(kw)
    return AISession(**base)


# ------------------------------------------------------------ ai_partner
def test_system_prompt_targets_language_and_level():
    p = build_system_prompt(_session(learning_language="tr", level="A2"))
    assert "practise Turkish" in p and "CEFR A2" in p and "Uzbek" in p
    assert "Never claim to be human" in p
    assert "native-like" in build_system_prompt(_session(level="native"))


def test_trimmed_history_starts_with_user_turn():
    s = _session()
    for i in range(5):
        s.add("user", f"u{i}")
        s.add("model", f"m{i}")
    hist = s.trimmed_history(3)  # last 3 = m3, u4, m4 -> drop leading model
    assert hist == [("user", "u4"), ("model", "m4")]


def test_remaining_free_messages(monkeypatch):
    monkeypatch.setattr(config, "AI_FREE_DAILY_MESSAGES", 15)
    assert remaining_free_messages(0, premium=False) == 15
    assert remaining_free_messages(15, premium=False) == 0
    assert remaining_free_messages(99, premium=False) == 0
    assert remaining_free_messages(99, premium=True) is None


def test_tashkent_day_boundary():
    # 19:30 UTC = 00:30 next day in Tashkent (UTC+5)
    assert tashkent_today(datetime(2026, 12, 17, 19, 30, tzinfo=timezone.utc)) == date(2026, 12, 18)
    assert tashkent_today(datetime(2026, 12, 17, 18, 59, tzinfo=timezone.utc)) == date(2026, 12, 17)


def test_session_store_idle():
    store = AISessionStore()
    s = store.start(_session())
    s.last_active = 1000.0
    assert store.idle_ids(now=1000.0 + 31 * 60) == [1]
    assert store.idle_ids(now=1000.0 + 5 * 60) == []
    assert store.end(1) is s and not store.has(1)


# ---------------------------------------------------------------- gemini
@pytest.fixture
def fake_client(monkeypatch):
    gen = AsyncMock(return_value=SimpleNamespace(text="  Hello!  "))
    client = SimpleNamespace(aio=SimpleNamespace(models=SimpleNamespace(generate_content=gen)))
    monkeypatch.setattr(gemini, "_get_client", lambda: client)
    return gen


def test_generate_returns_stripped_text(fake_client):
    assert run(gemini.generate("sys", [("user", "hi")])) == "Hello!"
    kwargs = fake_client.await_args.kwargs
    assert kwargs["model"] == config.GEMINI_MODEL
    assert kwargs["contents"][0].role == "user"
    assert kwargs["config"].system_instruction == "sys"


@pytest.mark.parametrize("effect", [RuntimeError("boom"), SimpleNamespace(text=None), SimpleNamespace(text="  ")])
def test_generate_failures_raise_gemini_error(fake_client, effect):
    if isinstance(effect, Exception):
        fake_client.side_effect = effect
    else:
        fake_client.return_value = effect
    with pytest.raises(gemini.GeminiError):
        run(gemini.generate("sys", [("user", "hi")]))


def test_generate_timeout(fake_client, monkeypatch):
    import asyncio

    async def slow(**_):
        await asyncio.sleep(1)
    fake_client.side_effect = slow
    monkeypatch.setattr(config, "GEMINI_TIMEOUT_SECONDS", -1.9)  # wait_for timeout ~0.1s
    with pytest.raises(gemini.GeminiError, match="timeout"):
        run(gemini.generate("sys", [("user", "hi")]))


def test_client_requires_key(monkeypatch):
    monkeypatch.setattr(gemini, "_client", None)
    monkeypatch.setattr(config, "AI_ENABLED", False)
    with pytest.raises(gemini.GeminiError):
        gemini._get_client()


# ---------------------------------------------------------------- topics
def test_fallback_topic_by_level_band():
    assert topics.fallback_topic("A1") in topics.FALLBACK_TOPICS["beginner"]
    assert topics.fallback_topic("C2") in topics.FALLBACK_TOPICS["advanced"]
    assert topics.fallback_topic(None) in topics.FALLBACK_TOPICS["intermediate"]


def test_generate_topic_uses_gemini_and_cleans_markdown(monkeypatch):
    gen = AsyncMock(return_value="**Yemek**\n1. Ne seversin?")
    monkeypatch.setattr(gemini, "generate", gen)
    text, from_ai = run(topics.generate_topic("tr", "A2", ["Spor"]))
    assert from_ai and text == "Yemek\n1. Ne seversin?"
    prompt = gen.await_args.args[1][0][1]
    assert "Turkish" in prompt and "A2" in prompt and "Spor" in prompt


def test_generate_topic_falls_back(monkeypatch):
    monkeypatch.setattr(gemini, "generate", AsyncMock(side_effect=gemini.GeminiError("x")))
    text, from_ai = run(topics.generate_topic("ja", "B2"))
    assert not from_ai and text in topics.FALLBACK_TOPICS["intermediate"]


# ----------------------------------------------------------------- stats
TODAY = date(2026, 12, 20)  # a Sunday


def test_compute_all_counts_last_7_days_only():
    matches = [
        {"user1_id": 1, "user2_id": 2, "started_at": "2026-12-19T10:00:00+00:00", "duration_seconds": 600},
        {"user1_id": 1, "user2_id": 3, "started_at": "2026-12-20T05:00:00+00:00", "duration_seconds": 330},
        {"user1_id": 1, "user2_id": 2, "started_at": "2026-12-10T10:00:00+00:00", "duration_seconds": 9999},  # too old
    ]
    ai = [{"user_id": 1, "day": "2026-12-18", "messages": 7}, {"user_id": 1, "day": "2026-12-01", "messages": 50}]
    stats = compute_all(matches, [1, 1, 2], ai, TODAY)
    s1 = stats[1]
    assert (s1.chats, s1.minutes, s1.messages, s1.ai_messages) == (2, 16, 2, 7)  # 930s -> 16 min
    assert s1.streak == 3  # 18, 19, 20 Dec
    assert s1.active_days == 3
    assert stats[2].chats == 1 and stats[2].messages == 1
    assert 4 not in stats


def test_match_day_uses_tashkent_time():
    # 20:00 UTC on 19 Dec is 01:00 on 20 Dec in Tashkent
    stats = compute_all([{"user1_id": 1, "user2_id": 2, "started_at": "2026-12-19T20:00:00Z"}], [], [], TODAY)
    assert stats[1].streak == 1


def test_streak_allows_today_not_yet_active():
    days = {date(2026, 12, 19), date(2026, 12, 18)}
    assert streak_from_days(days, TODAY) == 2
    assert streak_from_days({date(2026, 12, 17)}, TODAY) == 0


def test_weekly_stats_empty():
    assert WeeklyStats().is_empty
    assert not WeeklyStats(ai_messages=1).is_empty


# ----------------------------------------------------------------- cards
@pytest.mark.parametrize("lang", ["en", "ru", "uz", "xx"])
def test_cards_render_png(lang):
    for png in (
        render_stats_card(WeeklyStats(chats=3, minutes=1234, messages=99999, ai_messages=5, streak=12),
                          lang, (date(2026, 12, 14), TODAY)),
        render_welcome_card(lang, "Английский язык очень длинное название", "native"),
    ):
        img = Image.open(io.BytesIO(png))
        assert img.format == "PNG" and img.size == (1080, 1080)
