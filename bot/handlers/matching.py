import logging

from telegram import Update
from telegram.ext import ContextTypes, CallbackQueryHandler

from bot import db, keyboards
from bot.translations import t, language_name, interest_name
from bot.queue_manager import engine, QueueEntry
from bot.premium_utils import is_premium_active

logger = logging.getLogger(__name__)

async def _build_queue_entry(user: dict) -> QueueEntry:
    interests = set(await db.get_user_interests_async(user["id"]))
    filter_gender = None
    filter_interests = set()
    premium = is_premium_active(user)
    if premium:
        filter_gender = user.get("filter_gender")
        filter_interests = set(user.get("filter_interests") or [])
    return QueueEntry(
        telegram_id=user["telegram_id"],
        native_language=user["native_language"],
        learning_language=user["learning_language"],
        level=user["level"],
        gender=user["gender"],
        interests=interests,
        premium=premium,
        filter_gender=filter_gender,
        filter_interests=filter_interests,
    )

async def find_partner_entry(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en")

    if not user.get("native_language") or not user.get("learning_language"):
        await update.callback_query.message.reply_text(t("complete_onboarding_first", lang))
        return

    if engine.is_in_chat(telegram_id):
        await update.callback_query.message.reply_text(t("already_in_chat", lang))
        return

    if engine.is_in_queue(telegram_id):
        await update.callback_query.message.reply_text(t("already_in_queue", lang))
        return

    await db.set_status_async(telegram_id, "searching")
    msg = await update.callback_query.message.reply_text(
        t("searching", lang), reply_markup=keyboards.cancel_search_keyboard(lang)
    )

    entry = await _build_queue_entry(user)
    partner_entry = await engine.add_to_queue(entry)

    if partner_entry is None:
        # stays in queue; background poller (see main.py job queue) will
        # notify both users once a later joiner matches them.
        context.bot_data.setdefault("waiting_messages", {})[telegram_id] = msg.message_id
        return

    # Immediate match
    partner_user = await db.get_user_by_telegram_id_async(partner_entry.telegram_id)
    await _create_match_and_notify(context, user, partner_user)


import asyncio
import random

_GREETINGS = ["hi", "hello", "hey 👋", "hi there!", "hello 😊"]

async def _create_match_and_notify(context, user_a, user_b):
    match = await db.create_match_async(user_a["id"], user_b["id"])
    await engine.start_chat(user_a["telegram_id"], user_b["telegram_id"], match["id"])

    await asyncio.gather(
        db.set_status_async(user_a["telegram_id"], "chatting"),
        db.set_status_async(user_b["telegram_id"], "chatting"),
    )

    await asyncio.gather(
        _notify_match(context, user_a, user_b),
        _notify_match(context, user_b, user_a),
    )

async def _notify_match(context, recipient, partner):
    lang = recipient.get("ui_language", "en")

    interests = await db.get_user_interests_async(partner["id"])
    interests_str = ", ".join(interest_name(c, lang) for c in interests) or "-"
    text = t("partner_found", lang, learning=language_name(partner["learning_language"], lang),
             level=partner["level"], interests=interests_str)

    # 1. Send "partner found" first
    await context.bot.send_message(
        chat_id=recipient["telegram_id"], text=text,
        reply_markup=keyboards.chat_controls_keyboard(lang),
    )

    # 2. Simulated greeting, scheduled in the background. Awaiting the
    #    5-6 s sleep here used to block the handler, and because updates
    #    are processed one at a time, that froze the whole bot per match.
    context.application.create_task(
        _send_delayed_greeting(context, recipient["telegram_id"], partner["telegram_id"])
    )


async def _send_delayed_greeting(context, recipient_tid: int, partner_tid: int) -> None:
    await asyncio.sleep(random.uniform(5, 6))
    chat = engine.get_chat(recipient_tid)
    # Skip if the chat ended (or moved on to someone else) during the wait.
    if not chat or chat.get("partner_id") != partner_tid:
        return
    try:
        await context.bot.send_message(
            chat_id=recipient_tid,
            text=f"👤 Partner: {random.choice(_GREETINGS)}",
        )
    except Exception:
        logger.debug("Failed to send greeting to %s", recipient_tid, exc_info=True)

async def cancel_search(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en")

    await engine.remove_from_queue(telegram_id)
    await db.set_status_async(telegram_id, "idle")
    context.bot_data.setdefault("waiting_messages", {}).pop(telegram_id, None)

    await query.edit_message_text(t("search_cancelled", lang))
    from bot.handlers.menu import show_main_menu

    await show_main_menu(update, context, lang)


from time import time  # add to imports

async def queue_matchmaking_tick(context: ContextTypes.DEFAULT_TYPE) -> None:
    async with engine._lock:
        entries = list(engine._queue.values())

    entries.sort(key=lambda e: (not e.premium, e.joined_at))
    matched_ids = set()
    now = time()
    pairs = []

    # First pass: purely in-memory pairing under the lock. No DB or
    # network calls happen here, so the lock is held only briefly and
    # this loop can't be slowed down by Supabase/Telegram latency.
    for entry in entries:
        if entry.telegram_id in matched_ids:
            continue
        async with engine._lock:
            if entry.telegram_id not in engine._queue:
                continue
            partner = engine._find_best_match(entry)
            if not partner or partner.telegram_id in matched_ids or partner.telegram_id not in engine._queue:
                partner = None

            if not partner and (now - entry.joined_at) >= 45:
                partner = next(
                    (e for e in engine._queue.values()
                     if e.telegram_id != entry.telegram_id
                     and e.telegram_id not in matched_ids
                     and (now - e.joined_at) >= 45),
                    None,
                )
            if not partner:
                continue
            del engine._queue[entry.telegram_id]
            del engine._queue[partner.telegram_id]

        matched_ids.add(entry.telegram_id)
        matched_ids.add(partner.telegram_id)
        pairs.append((entry, partner))

    if not pairs:
        return

    # Second pass: all the slow work (DB lookups, Telegram sends, the
    # simulated-greeting sleep) happens outside the lock and concurrently
    # across pairs, instead of sequentially blocking the whole tick.
    async def _resolve_and_notify(entry, partner):
        user_a, user_b = await asyncio.gather(
            db.get_user_by_telegram_id_async(entry.telegram_id),
            db.get_user_by_telegram_id_async(partner.telegram_id),
        )
        if user_a and user_b:
            await _create_match_and_notify(context, user_a, user_b)

    await asyncio.gather(*(_resolve_and_notify(e, p) for e, p in pairs))

def matching_handlers() -> list:
    return [CallbackQueryHandler(cancel_search, pattern=r"^search:cancel$")]