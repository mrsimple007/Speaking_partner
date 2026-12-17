"""
Tinder-style profile discovery.

Swiping never opens a live chat by itself — it only ever writes to
lingo_swipes / lingo_swipe_matches. A match is a persistent record the
user can act on later from "❤️ My Matches", one at a time, using the
exact same single-active-chat rule the rest of the bot already
enforces (bot.queue_manager.engine.is_in_chat). This is what keeps
"10 likes sent, 5 liked back" from turning into 5 simultaneous relay
chats — see main.py's module docstring for the overall handler order.
"""
import random
from typing import Optional

from telegram import Update
from telegram.ext import ContextTypes, CallbackQueryHandler

from bot import db, keyboards
from bot.translations import t, language_name, interest_name, goal_name
from bot.queue_manager import engine
from bot.bans import banned_cache

DECK_BATCH_SIZE = 15


import logging
logger = logging.getLogger(__name__)

def match_partner_id(match: Optional[dict], user_id: int) -> Optional[int]:
    """The other participant's lingo_users.id, or None if `user_id` is
    not a participant of `match`. Callback data can be forged by a
    client, so a match_id from a button must never be trusted on its own."""
    if not match:
        return None
    u1, u2 = match.get("user1_id"), match.get("user2_id")
    if u1 == u2:
        return None
    if user_id == u1:
        return u2
    if user_id == u2:
        return u1
    return None


def format_anketa(user: dict, interests: list, lang: str) -> str:
    return t(
        "anketa_card", lang,
        native=language_name(user.get("native_language", ""), lang),
        learning=language_name(user.get("learning_language", ""), lang),
        level=user.get("level", "-"),
        goal=goal_name(user.get("learning_goal", "general"), lang),
        interests=", ".join(interest_name(c, lang) for c in interests) or "-",
    )


async def _next_candidate(context: ContextTypes.DEFAULT_TYPE, user: dict) -> Optional[dict]:
    deck = context.user_data.get("swipe_deck")
    if not deck:
        exclude = await db.get_swiped_ids_async(user["id"])
        interests = set(await db.get_user_interests_async(user["id"]))
        deck = await db.get_swipe_candidates_async(
            user["id"], exclude, user["learning_language"], user["level"], interests, DECK_BATCH_SIZE
        )
        context.user_data["swipe_deck"] = deck
    if not deck:
        return None
    return deck.pop(0)

async def show_next_card(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    telegram_id = update.effective_user.id
    logger.info("show_next_card called for telegram_id=%s", telegram_id)
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en")
    target = update.callback_query.message if update.callback_query else update.message

    if not user.get("learning_language"):
        logger.info("show_next_card: user %s hasn't finished onboarding", telegram_id)
        await target.reply_text(t("complete_onboarding_first", lang))
        return

    candidate = await _next_candidate(context, user)
    if candidate is None:
        logger.info("show_next_card: no candidates left for telegram_id=%s", telegram_id)
        await target.reply_text(t("no_more_profiles", lang), reply_markup=keyboards.find_and_settings_keyboard(lang))
        return

    logger.info("show_next_card: showing candidate_id=%s to telegram_id=%s", candidate["id"], telegram_id)
    interests = await db.get_user_interests_async(candidate["id"])
    text = (
        f"{t('anketa_intro', lang)}\n\n"
        f"{t('anketa_howto', lang)}\n\n"
        f"{format_anketa(candidate, interests, lang)}"
    )
    await target.reply_text(text, reply_markup=keyboards.swipe_keyboard(lang, candidate["id"], src="deck"))



async def start_discover(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.info("start_discover called for telegram_id=%s", update.effective_user.id)
    context.user_data.pop("swipe_deck", None)
    await show_next_card(update, context)


async def start_discover(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop("swipe_deck", None)  # fresh deck each time menu:discover is opened
    await show_next_card(update, context)

async def handle_swipe(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    logger.info("handle_swipe FIRED: callback_data=%s from telegram_id=%s", query.data, update.effective_user.id)

    try:
        await query.answer()
    except Exception:
        logger.exception("query.answer() failed in handle_swipe")

    action, target_id_str, src = query.data.split(":")[1:4]
    target_id = int(target_id_str)

    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en")
    logger.info("handle_swipe: user_id=%s action=%s target_id=%s src=%s", user["id"], action, target_id, src)

    target_user = await db.get_user_by_id_async(target_id)
    if target_user is None or target_id == user["id"]:
        # Forged/stale callback: unknown user, or a swipe on yourself
        # (which would otherwise produce a self-match).
        logger.warning("Rejected swipe from user_id=%s on target_id=%s", user["id"], target_id)
        return

    await db.record_swipe_async(user["id"], target_id, action)
    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except Exception:
        logger.exception("edit_message_reply_markup failed in handle_swipe")

    if action == "like":
        if await db.has_liked_async(target_id, user["id"]):
            logger.info("Mutual like detected: user_id=%s <-> target_id=%s", user["id"], target_id)
            match = await db.create_swipe_match_async(user["id"], target_id)
            await _notify_match(context, user, target_user, match)
        else:
            logger.info("One-sided like: user_id=%s -> target_id=%s", user["id"], target_id)
            await _notify_incoming_like(context, target_user, user)
            try:
                await query.message.reply_text(t("like_sent_notice", lang))
            except Exception:
                logger.exception("Failed to send like_sent_notice")

    if src == "deck":
        await show_next_card(update, context)

    logger.info("handle_swipe COMPLETED for telegram_id=%s", telegram_id)



async def _notify_incoming_like(context, recipient: dict, liker: dict) -> None:
    lang = recipient.get("ui_language", "en")
    interests = await db.get_user_interests_async(liker["id"])
    text = t("someone_liked_you", lang) + "\n\n" + format_anketa(liker, interests, lang)
    try:
        await context.bot.send_message(
            chat_id=recipient["telegram_id"], text=text,
            reply_markup=keyboards.swipe_keyboard(lang, liker["id"], src="incoming"),
        )
    except Exception:
        pass


async def _notify_match(context, user_a: dict, user_b: dict, match: dict) -> None:
    for recipient, partner in ((user_a, user_b), (user_b, user_a)):
        lang = recipient.get("ui_language", "en")
        text = t("its_a_match", lang, learning=language_name(partner["learning_language"], lang))
        try:
            await context.bot.send_message(
                chat_id=recipient["telegram_id"], text=text,
                reply_markup=keyboards.match_result_keyboard(lang, match["id"]),
            )
        except Exception:
            pass


async def show_matches(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en")
    target = update.callback_query.message if update.callback_query else update.message

    matches = await db.get_user_matches_async(user["id"])
    if not matches:
        await target.reply_text(t("no_matches_yet", lang), reply_markup=keyboards.find_and_settings_keyboard(lang))
        return

    await target.reply_text(t("my_matches_header", lang))
    for m in matches:
        p = m["partner"]
        label = f"{language_name(p['learning_language'], lang)} · {p.get('level', '-')} · {goal_name(p.get('learning_goal', 'general'), lang)}"
        await target.reply_text(label, reply_markup=keyboards.match_result_keyboard(lang, m["match_id"], compact=True))

import asyncio

async def start_match_chat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    match_id = int(query.data.split(":")[2])

    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en")

    match = await db.get_match_by_id_async(match_id)
    partner_db_id = match_partner_id(match, user["id"])
    if partner_db_id is None:
        # Not a participant of this match (forged or stale button).
        logger.warning("Rejected matchchat:start match_id=%s by user_id=%s", match_id, user["id"])
        await query.message.reply_text(t("match_not_found", lang))
        return
    partner = await db.get_user_by_id_async(partner_db_id)
    if not partner or banned_cache.is_banned(partner["telegram_id"]):
        await query.message.reply_text(t("match_not_found", lang))
        return

    if engine.is_in_chat(telegram_id) or engine.is_in_queue(telegram_id):
        await query.message.reply_text(t("already_in_chat", lang))
        return

    # In-memory only — no lingo_matches row, no message logging.
    # source="swipe" so chat.py never looks this id up in lingo_matches.
    # try_start_chat re-checks both users under the engine lock, so a
    # concurrent start or queue match can't be overwritten.
    started = await engine.try_start_chat(
        telegram_id, partner["telegram_id"], match_id, source="swipe"
    )
    if not started:
        await query.message.reply_text(t("partner_busy", lang))
        return
    await asyncio.gather(
        db.set_status_async(telegram_id, "chatting"),
        db.set_status_async(partner["telegram_id"], "chatting"),
    )

    from bot.handlers.matching import _notify_match
    await asyncio.gather(
        _notify_match(context, user, partner),
        _notify_match(context, partner, user),
    )

def swipe_handlers() -> list:
    return [
        CallbackQueryHandler(handle_swipe, pattern=r"^swipe:(like|pass):\d+:(deck|incoming)$"),
        CallbackQueryHandler(start_match_chat, pattern=r"^matchchat:start:\d+$"),
    ]