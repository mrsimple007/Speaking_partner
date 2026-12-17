"""
AI partner chat + topic cards.

Gemini calls take seconds and updates are processed one at a time, so
every Gemini call runs in a background task (context.application.
create_task); a per-session lock keeps one user's messages in order.
"""
import logging
from time import time
from typing import Optional

from telegram import Update
from telegram.error import Forbidden
from telegram.ext import CallbackQueryHandler, ContextTypes

from bot import config, db, gemini, keyboards
from bot.ai_partner import (
    MAX_USER_MESSAGE_CHARS,
    OPENING_INSTRUCTION,
    AISession,
    ai_sessions,
    build_system_prompt,
    remaining_free_messages,
    tashkent_today,
    topic_instruction,
)
from bot.premium_utils import is_premium_active
from bot.queue_manager import engine
from bot.topics import generate_topic, topic_title
from bot.translations import language_name, t
from bot.utils import typing

logger = logging.getLogger(__name__)

AI_PREFIX = "🤖 "
MAX_HISTORY_KEPT = 40
RECENT_TOPICS_KEPT = 5


def _today() -> str:
    return tashkent_today().isoformat()


def _level_label(level: Optional[str], lang: str) -> str:
    return t("level_native", lang) if level == "native" else (level or "-")


async def _used_today(user_db_id: int) -> int:
    try:
        return await db.get_ai_usage_async(user_db_id, _today())
    except Exception:
        # Fail open: a DB hiccup shouldn't block practice.
        logger.exception("AI usage lookup failed for user_id=%s", user_db_id)
        return 0


async def end_ai_session(telegram_id: int) -> Optional[AISession]:
    """Ends the user's AI session (if any) and resets their status."""
    session = ai_sessions.end(telegram_id)
    if session:
        try:
            await db.set_status_async(telegram_id, "idle")
        except Exception:
            logger.exception("set_status failed ending AI session for %s", telegram_id)
    return session


# ---------------------------------------------------------------
# Start / end / switch to human
# ---------------------------------------------------------------
async def ai_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    if not user:
        await query.answer()
        return
    lang = user.get("ui_language", "en")

    if not config.AI_ENABLED:
        await query.answer(t("ai_unavailable", lang), show_alert=True)
        return
    if ai_sessions.has(telegram_id):
        await query.answer(t("ai_already", lang), show_alert=True)
        return
    if engine.is_in_chat(telegram_id):
        await query.answer(t("already_in_chat", lang), show_alert=True)
        return
    await query.answer()

    from bot.handlers.subscribe import ensure_subscribed
    if not await ensure_subscribed(update, context, lang):
        return
    if not user.get("learning_language"):
        await query.message.reply_text(t("complete_onboarding_first", lang))
        return

    premium = is_premium_active(user)
    remaining = None
    if not premium:
        remaining = remaining_free_messages(await _used_today(user["id"]), premium=False)
        if remaining <= 0:
            await query.message.reply_text(
                t("ai_limit_reached", lang, limit=config.AI_FREE_DAILY_MESSAGES),
                reply_markup=keyboards.ai_limit_keyboard(lang),
            )
            return

    # Leave the human queue (if searching) — the AI replaces the wait.
    await engine.remove_from_queue(telegram_id)
    context.bot_data.setdefault("waiting_messages", {}).pop(telegram_id, None)
    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except Exception:
        pass

    session = ai_sessions.start(AISession(
        telegram_id=telegram_id,
        user_db_id=user["id"],
        learning_language=user.get("learning_language") or "en",
        native_language=user.get("native_language") or "",
        level=user.get("level") or "B1",
        ui_language=lang,
        premium=premium,
    ))
    await db.set_status_async(telegram_id, "ai_chat")
    logger.info("AI session started for telegram_id=%s", telegram_id)

    intro = t(
        "ai_intro", lang,
        language=language_name(session.learning_language, lang),
        level=_level_label(session.level, lang),
    )
    limit_line = t("ai_unlimited", lang) if premium else t("ai_free_left", lang, remaining=remaining)
    await query.message.reply_text(
        f"{intro}\n\n{limit_line}", reply_markup=keyboards.ai_controls_keyboard(lang)
    )
    context.application.create_task(_ai_opening(context, session))


async def _ai_opening(context: ContextTypes.DEFAULT_TYPE, session: AISession) -> None:
    """First AI message (not counted towards the daily limit). Falls back
    to a static topic card if Gemini fails."""
    async with session.get_lock():
        if ai_sessions.get(session.telegram_id) is not session:
            return
        await typing(context, session.telegram_id)
        session.add("user", OPENING_INSTRUCTION)
        try:
            reply = await gemini.generate(
                build_system_prompt(session), session.trimmed_history(config.AI_HISTORY_TURNS)
            )
        except gemini.GeminiError:
            session.history.pop()
            topic, _ = await generate_topic(session.learning_language, session.level)
            await _safe_send(context, session.telegram_id,
                             t("topic_card", session.ui_language, topic=topic))
            return
        session.add("model", reply)
        await _safe_send(context, session.telegram_id, AI_PREFIX + reply)


async def ai_end(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en") if user else "en"

    session = await end_ai_session(telegram_id)
    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except Exception:
        pass
    if not session:
        await query.message.reply_text(
            t("not_in_chat", lang), reply_markup=keyboards.main_menu_keyboard(lang)
        )
        return
    await query.message.reply_text(
        t("ai_ended", lang, count=session.messages_sent),
        reply_markup=keyboards.find_and_settings_keyboard(lang),
    )


async def ai_switch_to_human(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    await end_ai_session(update.effective_user.id)
    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except Exception:
        pass
    from bot.handlers.matching import find_partner_entry
    await find_partner_entry(update, context)


# ---------------------------------------------------------------
# Messages (called from chat.relay_priority_guard)
# ---------------------------------------------------------------
async def handle_ai_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    telegram_id = update.effective_user.id
    session = ai_sessions.get(telegram_id)
    msg = update.message
    if session is None or msg is None:
        return
    lang = session.ui_language
    if not msg.text:
        await msg.reply_text(t("ai_text_only", lang))
        return
    if len(msg.text) > MAX_USER_MESSAGE_CHARS:
        await msg.reply_text(t("ai_too_long", lang, max=MAX_USER_MESSAGE_CHARS))
        return
    session.last_active = time()
    context.application.create_task(_ai_reply(context, session, msg.text))


async def _ai_reply(context: ContextTypes.DEFAULT_TYPE, session: AISession, text: str) -> None:
    lang = session.ui_language
    tid = session.telegram_id
    async with session.get_lock():
        if ai_sessions.get(tid) is not session:
            return  # ended while waiting for the lock

        if not session.premium:
            used = await _used_today(session.user_db_id)
            if remaining_free_messages(used, premium=False) <= 0:
                await _safe_send(
                    context, tid,
                    t("ai_limit_reached", lang, limit=config.AI_FREE_DAILY_MESSAGES),
                    reply_markup=keyboards.ai_limit_keyboard(lang),
                )
                return

        session.add("user", text)
        await typing(context, tid)
        try:
            reply = await gemini.generate(
                build_system_prompt(session), session.trimmed_history(config.AI_HISTORY_TURNS)
            )
        except gemini.GeminiError:
            session.history.pop()
            await _safe_send(context, tid, t("ai_error", lang))
            return

        if ai_sessions.get(tid) is not session:
            return
        session.add("model", reply)
        session.history = session.history[-MAX_HISTORY_KEPT:]
        session.messages_sent += 1

        count = None
        try:
            count = await db.increment_ai_usage_async(session.user_db_id, _today())
        except Exception:
            logger.exception("AI usage increment failed for user_id=%s", session.user_db_id)

        out = AI_PREFIX + reply
        if not session.premium and count is not None:
            remaining = remaining_free_messages(count, premium=False)
            if remaining <= 3:
                out += "\n\n" + t("ai_free_left", lang, remaining=remaining)
        await _safe_send(context, tid, out)


async def _safe_send(context, chat_id: int, text: str, reply_markup=None) -> None:
    try:
        await context.bot.send_message(chat_id=chat_id, text=text, reply_markup=reply_markup)
    except Forbidden:
        # User blocked the bot: drop their AI session.
        await end_ai_session(chat_id)
    except Exception:
        logger.exception("Failed to send AI message to %s", chat_id)


# ---------------------------------------------------------------
# Topic cards (AI chats and human chats)
# ---------------------------------------------------------------
def _topic_key(telegram_id: int) -> Optional[tuple]:
    if ai_sessions.has(telegram_id):
        return ("ai", telegram_id)
    chat = engine.get_chat(telegram_id)
    if chat:
        return ("chat",) + tuple(sorted((telegram_id, chat["partner_id"])))
    return None


async def topic_new(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en") if user else "en"

    key = _topic_key(telegram_id)
    if key is None or user is None:
        await query.answer(t("topic_not_in_chat", lang), show_alert=True)
        return

    last_by_key = context.bot_data.setdefault("topic_last", {})
    now = time()
    if now - last_by_key.get(key, 0) < config.TOPIC_COOLDOWN_SECONDS:
        await query.answer(t("topic_cooldown", lang), show_alert=True)
        return
    last_by_key[key] = now
    await query.answer()

    session = ai_sessions.get(telegram_id)
    if session:
        context.application.create_task(_ai_topic(context, session))
    else:
        partner_id = engine.get_chat(telegram_id)["partner_id"]
        context.application.create_task(_human_topic(context, user, partner_id, key))


async def _ai_topic(context: ContextTypes.DEFAULT_TYPE, session: AISession) -> None:
    async with session.get_lock():
        if ai_sessions.get(session.telegram_id) is not session:
            return
        await typing(context, session.telegram_id)
        topic, _ = await generate_topic(session.learning_language, session.level, session.recent_topics)
        session.recent_topics = (session.recent_topics + [topic_title(topic)])[-RECENT_TOPICS_KEPT:]
        await _safe_send(context, session.telegram_id, t("topic_card", session.ui_language, topic=topic))

        # Let the AI open the topic (not counted towards the daily limit).
        session.add("user", topic_instruction(topic))
        try:
            reply = await gemini.generate(
                build_system_prompt(session), session.trimmed_history(config.AI_HISTORY_TURNS)
            )
        except gemini.GeminiError:
            session.history.pop()
            return
        if ai_sessions.get(session.telegram_id) is session:
            session.add("model", reply)
            await _safe_send(context, session.telegram_id, AI_PREFIX + reply)


async def _human_topic(context: ContextTypes.DEFAULT_TYPE, user: dict, partner_id: int, key: tuple) -> None:
    """One topic for both people, in the requester's learning language
    (in an exchange pair that's the partner's native language; otherwise
    they share it)."""
    recent = context.bot_data.setdefault("topic_recent", {}).setdefault(key, [])
    topic, _ = await generate_topic(user.get("learning_language") or "en", user.get("level"), recent)
    recent.append(topic_title(topic))
    del recent[:-RECENT_TOPICS_KEPT]

    lang = user.get("ui_language", "en")
    await _safe_send(context, user["telegram_id"], t("topic_card", lang, topic=topic))
    partner = await db.get_user_by_telegram_id_async(partner_id)
    partner_lang = partner.get("ui_language", "en") if partner else "en"
    try:
        await context.bot.send_message(
            chat_id=partner_id, text=t("topic_card_from_partner", partner_lang, topic=topic)
        )
    except Exception:
        logger.debug("Could not send topic to partner %s", partner_id, exc_info=True)


# ---------------------------------------------------------------
# Maintenance
# ---------------------------------------------------------------
async def close_idle_ai_sessions(context: ContextTypes.DEFAULT_TYPE) -> int:
    closed = 0
    for telegram_id in ai_sessions.idle_ids():
        session = await end_ai_session(telegram_id)
        if not session:
            continue
        closed += 1
        try:
            await context.bot.send_message(
                chat_id=telegram_id,
                text=t("ai_idle_ended", session.ui_language),
                reply_markup=keyboards.find_and_settings_keyboard(session.ui_language),
            )
        except Exception:
            pass
    return closed


def ai_handlers() -> list:
    return [
        CallbackQueryHandler(ai_start, pattern=r"^ai:start$"),
        CallbackQueryHandler(ai_end, pattern=r"^ai:end$"),
        CallbackQueryHandler(ai_switch_to_human, pattern=r"^ai:human$"),
        CallbackQueryHandler(topic_new, pattern=r"^topic:new$"),
    ]
