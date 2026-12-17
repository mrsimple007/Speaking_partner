"""
Weekly practice stats: /stats on demand, and a Sunday-evening card
(19:00 Tashkent) for everyone who practised that week and hasn't opted out.
"""
import asyncio
import logging
from datetime import datetime, time as dtime, timedelta, timezone
from typing import Optional

from telegram import Update
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from bot import db, keyboards
from bot.ai_partner import TASHKENT_TZ, tashkent_today
from bot.cards import render_stats_card
from bot.stats import STREAK_LOOKBACK_DAYS, WEEK_DAYS, WeeklyStats, compute_all, week_label_range
from bot.translations import t

logger = logging.getLogger(__name__)

WEEKLY_SEND_TIME = dtime(19, 0, tzinfo=TASHKENT_TZ)
WEEKLY_SEND_DAYS = (0,)  # PTB: 0 = Sunday
SEND_DELAY_SECONDS = 0.05


def _windows(today) -> tuple:
    """(week_since_iso, lookback_since_iso, lookback_since_day) in UTC/ISO."""
    local_midnight = datetime(today.year, today.month, today.day, tzinfo=TASHKENT_TZ)
    week_since = (local_midnight - timedelta(days=WEEK_DAYS - 1)).astimezone(timezone.utc)
    lookback_since = (local_midnight - timedelta(days=STREAK_LOOKBACK_DAYS - 1)).astimezone(timezone.utc)
    lookback_day = (today - timedelta(days=STREAK_LOOKBACK_DAYS - 1)).isoformat()
    return week_since.isoformat(), lookback_since.isoformat(), lookback_day


def caption_for(stats: WeeklyStats, lang: str) -> str:
    cheer = t("stats_cheer_streak" if stats.streak >= 3 else "stats_cheer_default", lang)
    return t(
        "stats_caption", lang,
        minutes=stats.minutes, chats=stats.chats, messages=stats.messages,
        ai=stats.ai_messages, streak=stats.streak, cheer=cheer,
    )


async def stats_for_user(user_db_id: int, today=None) -> WeeklyStats:
    today = today or tashkent_today()
    week_since, lookback_since, lookback_day = _windows(today)
    matches, senders, ai_rows = await asyncio.gather(
        db.get_matches_since_async(lookback_since, user_id=user_db_id),
        db.get_message_senders_since_async(week_since, user_id=user_db_id),
        db.get_ai_usage_since_async(lookback_day, user_id=user_db_id),
    )
    return compute_all(matches, senders, ai_rows, today).get(user_db_id, WeeklyStats())


async def _send_card(bot, chat_id: int, stats: WeeklyStats, lang: str, today, enabled: bool) -> None:
    png = await asyncio.to_thread(render_stats_card, stats, lang, tuple(week_label_range(today)))
    await bot.send_photo(
        chat_id=chat_id, photo=png, caption=caption_for(stats, lang),
        reply_markup=keyboards.stats_keyboard(lang, enabled=enabled),
    )


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    if not user:
        return
    lang = user.get("ui_language", "en")
    if not user.get("learning_language"):
        await update.message.reply_text(t("complete_onboarding_first", lang))
        return

    enabled = user.get("weekly_stats_enabled", True) is not False
    today = tashkent_today()
    stats = await stats_for_user(user["id"], today)
    if stats.is_empty:
        await update.message.reply_text(
            t("stats_empty", lang), reply_markup=keyboards.stats_keyboard(lang, enabled=enabled)
        )
        return
    await _send_card(context.bot, telegram_id, stats, lang, today, enabled)


async def stats_toggle(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    telegram_id = update.effective_user.id
    enable = query.data == "stats:on"
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en") if user else "en"
    await db.set_weekly_stats_enabled_async(telegram_id, enable)
    try:
        await query.edit_message_reply_markup(reply_markup=keyboards.stats_keyboard(lang, enabled=enable))
    except Exception:
        pass
    await query.message.reply_text(t("stats_on_done" if enable else "stats_off_done", lang))


async def weekly_stats_job(context: ContextTypes.DEFAULT_TYPE, today=None) -> dict:
    """Sends the weekly card to every opted-in user with activity this week."""
    today = today or tashkent_today()
    week_since, lookback_since, lookback_day = _windows(today)
    try:
        recipients, matches, senders, ai_rows = await asyncio.gather(
            db.get_weekly_stats_recipients_async(),
            db.get_matches_since_async(lookback_since),
            db.get_message_senders_since_async(week_since),
            db.get_ai_usage_since_async(lookback_day),
        )
    except Exception:
        logger.exception("Weekly stats: data fetch failed")
        return {"sent": 0, "failed": 0, "skipped": 0}

    all_stats = compute_all(matches, senders, ai_rows, today)
    sent = failed = skipped = 0
    for user in recipients:
        stats: Optional[WeeklyStats] = all_stats.get(user["id"])
        if stats is None or stats.is_empty:
            skipped += 1
            continue
        try:
            await _send_card(context.bot, user["telegram_id"], stats,
                             user.get("ui_language") or "en", today, enabled=True)
            sent += 1
        except Exception:
            failed += 1
            logger.debug("Weekly stats send failed for %s", user["telegram_id"], exc_info=True)
        await asyncio.sleep(SEND_DELAY_SECONDS)

    logger.info("Weekly stats: sent=%s failed=%s skipped=%s", sent, failed, skipped)
    return {"sent": sent, "failed": failed, "skipped": skipped}


def stats_handlers() -> list:
    return [
        CommandHandler("stats", stats_command),
        CallbackQueryHandler(stats_toggle, pattern=r"^stats:(on|off)$"),
    ]
