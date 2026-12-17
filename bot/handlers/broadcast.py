"""
Admin broadcast: /send

Presents a menu with three choices:
  1. Full — an announcement message about the swipe feature, then a
     separate message with a real discovery card (2 messages per user).
  2. Anketa only — skip the announcement, just send the discovery card.
  3. Test — send both messages only to the admin who triggered /send,
     so you can preview exactly what users will see before broadcasting.

Only usable by IDs in config.ADMIN_IDS.
"""
import asyncio
import logging

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes, CommandHandler, CallbackQueryHandler

from bot import config, db, keyboards
from bot.translations import t
from bot.handlers.swipe import format_anketa

logger = logging.getLogger(__name__)

SEND_DELAY_SECONDS = 0.05  # ~20 messages/sec, safely under Telegram's broad limits


async def _send_announcement(context: ContextTypes.DEFAULT_TYPE, telegram_id: int, lang: str) -> None:
    await context.bot.send_message(
        chat_id=telegram_id,
        text=t("swipe_announcement_standalone", lang),
        parse_mode=ParseMode.HTML,
    )


async def _send_anketa(context: ContextTypes.DEFAULT_TYPE, user: dict) -> bool:
    """Returns True if a real candidate card was sent, False if the
    user had no available candidate and got a fallback message instead."""
    telegram_id = user["telegram_id"]
    lang = user.get("ui_language", "en")

    exclude = await db.get_swiped_ids_async(user["id"])
    interests = set(await db.get_user_interests_async(user["id"]))
    candidates = await db.get_swipe_candidates_async(
        user["id"], exclude, user["learning_language"], user.get("level", ""), interests, limit=1
    )

    if candidates:
        candidate = candidates[0]
        cand_interests = await db.get_user_interests_async(candidate["id"])
        text = (
            f"{t('anketa_intro', lang)}\n"
            f"{t('anketa_howto', lang)}\n\n"
            f"{format_anketa(candidate, cand_interests, lang)}"
        )
        await context.bot.send_message(
            chat_id=telegram_id, text=text,
            reply_markup=keyboards.swipe_keyboard(lang, candidate["id"], src="deck"),
        )
        return True

    await context.bot.send_message(
        chat_id=telegram_id,
        text=t("no_more_profiles", lang),
        reply_markup=keyboards.find_and_settings_keyboard(lang),
    )
    return False


async def _community_worker(context: ContextTypes.DEFAULT_TYPE, admin_chat_id: int,
                            target_users: list) -> None:
    sent = failed = 0
    for u in target_users:
        lang = u.get("ui_language") or "en"
        try:
            await context.bot.send_message(
                chat_id=u["telegram_id"],
                text=t("community_announcement", lang),
                reply_markup=keyboards.community_keyboard(lang),
            )
            sent += 1
        except Exception:
            failed += 1
        await asyncio.sleep(SEND_DELAY_SECONDS)
    summary = f"👥 Club announcement done\n\n📨 Sent: {sent}\n❌ Failed: {failed}"
    logger.info(summary.replace("\n", " | "))
    try:
        await context.bot.send_message(chat_id=admin_chat_id, text=summary)
    except Exception:
        logger.exception("Failed to send club summary to admin_chat_id=%s", admin_chat_id)


async def _broadcast_worker(context: ContextTypes.DEFAULT_TYPE, admin_chat_id: int,
                             mode: str, target_users: list) -> None:
    logger.info("Broadcast worker starting: mode=%s target_count=%s", mode, len(target_users))

    total = len(target_users)
    announcements_sent = 0
    anketas_sent = 0
    anketas_fallback = 0
    failed = 0

    for u in target_users:
        telegram_id = u["telegram_id"]
        lang = u.get("ui_language", "en")
        try:
            if mode in ("full", "test"):
                await _send_announcement(context, telegram_id, lang)
                announcements_sent += 1
                await asyncio.sleep(SEND_DELAY_SECONDS)

            got_candidate = await _send_anketa(context, u)
            if got_candidate:
                anketas_sent += 1
            else:
                anketas_fallback += 1

        except Exception:
            failed += 1
            logger.exception("Broadcast failed for telegram_id=%s", telegram_id)

        await asyncio.sleep(SEND_DELAY_SECONDS)

    summary = (
        f"📣 Broadcast complete (mode: {mode})\n\n"
        f"👥 Target users: {total}\n"
        f"📨 Announcements sent: {announcements_sent}\n"
        f"🎯 Anketas sent: {anketas_sent}\n"
        f"🈳 Anketas with no candidate: {anketas_fallback}\n"
        f"❌ Failed: {failed}"
    )
    logger.info(summary.replace("\n", " | "))
    try:
        await context.bot.send_message(chat_id=admin_chat_id, text=summary)
    except Exception:
        logger.exception("Failed to send broadcast summary to admin_chat_id=%s", admin_chat_id)


async def send_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    telegram_id = update.effective_user.id
    if telegram_id not in config.ADMIN_IDS:
        logger.warning("Unauthorized /send attempt by telegram_id=%s", telegram_id)
        return

    await update.message.reply_text(
        "📣 What would you like to send?",
        reply_markup=keyboards.broadcast_choice_keyboard(),
    )


async def broadcast_choice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    telegram_id = update.effective_user.id

    if telegram_id not in config.ADMIN_IDS:
        try:
            await query.answer()
        except Exception:
            pass
        return

    mode = query.data.split(":")[1]  # full | anketa_only | test | community | community_test
    try:
        await query.answer()
    except Exception:
        pass

    try:
        await query.edit_message_text(f"⏳ Starting broadcast (mode: {mode})...")
    except Exception:
        pass

    if mode in ("community", "community_test") and not config.COMMUNITY_GROUP_URL:
        await query.message.reply_text("⚠️ COMMUNITY_GROUP_URL is not set.")
        return

    if mode in ("test", "community_test"):
        admin_user = await db.get_user_by_telegram_id_async(telegram_id)
        if not admin_user:
            await query.message.reply_text("⚠️ Couldn't find your own user record — have you run /start?")
            return
        target_users = [admin_user]
    else:
        # Paged: a plain select silently stops at 1000 rows.
        target_users = await db.get_onboarded_users_for_broadcast_async()

    logger.info(
        "Admin telegram_id=%s triggered broadcast mode=%s target_count=%s",
        telegram_id, mode, len(target_users),
    )

    # Fire-and-forget: don't block the bot's event loop while
    # potentially hundreds of sends go out.
    if mode.startswith("community"):
        context.application.create_task(_community_worker(context, telegram_id, target_users))
    else:
        context.application.create_task(_broadcast_worker(context, telegram_id, mode, target_users))


def broadcast_handlers() -> list:
    return [
        CommandHandler("send", send_command),
        CallbackQueryHandler(
            broadcast_choice_handler,
            pattern=r"^broadcast:(full|anketa_only|test|community|community_test)$",
        ),
    ]