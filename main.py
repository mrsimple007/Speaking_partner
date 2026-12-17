"""
LingoMatch Bot — entrypoint.

Handler priority (python-telegram-bot processes in registration order):
  0. Subscription check button        ← check_subscription (always reachable, any state)
  1. Onboarding ConversationHandler   ← catches /start + onboarding callbacks
  2. Edit-profile ConversationHandler ← catches profile-edit callbacks
  3. Premium handlers                 ← plan selection, card/stars, admin approve/decline,
                                         receipt submission (photo/doc/text while awaiting_receipt)
  4. Main-menu router                 ← menu: callbacks
  5. Matching handlers                ← search:cancel
  6. In-chat controls                 ← chat:end / chat:next / chat:report / report_reason:
  7. Settings handlers                ← settings: / delete: / ui_lang:
  8. Admin commands                   ← /admin
  9. Convenience commands             ← /menu /profile /premium /invite /share /leaderboard
 10. Message relay                    ← everything else (MessageHandler ALL)
"""
import logging

from telegram.ext import Application, CommandHandler

from bot import config
from bot.bans import ban_guard_handler, banned_cache
from bot.config import BOT_TOKEN, WAITING_QUEUE_POLL_SECONDS
from bot.handlers.onboarding import build_onboarding_conversation
from bot.handlers.menu       import menu_handler
from bot.handlers.matching   import matching_handlers, queue_matchmaking_tick
from bot.handlers.chat       import chat_handlers, priority_relay_handler
from bot.handlers.profile    import build_edit_profile_conversation
from bot.handlers.premium    import premium_handlers
from bot.handlers.settings   import settings_handlers
from bot.handlers.admin      import admin_handler
from bot.referral   import referral_handlers
from bot.handlers.subscribe        import subscription_handlers
from telegram.ext import CommandHandler 
from bot.handlers.swipe import swipe_handlers
from bot.handlers.broadcast import broadcast_handlers
from bot.handlers.ai_chat import ai_handlers, close_idle_ai_sessions
from bot.handlers.stats import stats_handlers, weekly_stats_job, WEEKLY_SEND_TIME, WEEKLY_SEND_DAYS

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("telegram").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

async def _log_unhandled_callback(update, context):
    logger.warning("UNHANDLED callback_data reached fallback: %s", update.callback_query.data)

from telegram.ext import CallbackQueryHandler as _CQH


async def _refresh_banned_cache() -> None:
    from bot import db
    banned_cache.replace(await db.get_banned_telegram_ids_async())


async def _maintenance_tick(context) -> None:
    """Expires lapsed Premium and re-syncs the banned-user cache."""
    from bot import db
    try:
        expired = await db.expire_lapsed_premium_async()
        if expired:
            logger.info("Expired Premium for %s user(s)", expired)
    except Exception:
        logger.exception("Premium expiry sweep failed")
    try:
        await _refresh_banned_cache()
    except Exception:
        logger.exception("Banned cache refresh failed")
    try:
        closed = await close_idle_ai_sessions(context)
        if closed:
            logger.info("Closed %s idle AI session(s)", closed)
    except Exception:
        logger.exception("Idle AI session cleanup failed")


async def _post_init(app) -> None:
    logger.info("AI partner: %s (model=%s)", "enabled" if config.AI_ENABLED else "disabled — GEMINI_API_KEY not set",
                config.GEMINI_MODEL)
    from bot.commands import register_commands
    registered = await register_commands(app.bot)
    logger.info("Registered %s/3 command lists (en default, uz, ru)", registered)
    if not config.NOTIFICATION_ADMIN_IDS:
        logger.warning("No NOTIFICATION_ADMIN_IDS / ADMIN_IDS set: card payment requests will reach nobody")
    try:
        await _refresh_banned_cache()
        logger.info("Loaded %s banned user(s)", len(banned_cache))
    except Exception:
        logger.exception("Could not load banned users at startup")


def main() -> None:
    app = Application.builder().token(BOT_TOKEN).post_init(_post_init).build()

    # -2. Ban guard — stops every update from a banned user first.
    app.add_handler(ban_guard_handler(), group=-2)

    # 0. Priority relay guard — must win over any other catch-all
    #    MessageHandler whenever the sender is mid-chat.
    app.add_handler(priority_relay_handler(), group=-1)
    app.add_handler(_CQH(_log_unhandled_callback), group=999)

    # 0b. Subscription "✅ Check" button — registered before any
    #     ConversationHandler so it's always reachable no matter what
    #     state a user's conversation (onboarding, edit-profile) is in.
    for h in subscription_handlers():
        app.add_handler(h)

    # 1. Onboarding
    app.add_handler(build_onboarding_conversation())

    # 2. Edit profile
    app.add_handler(build_edit_profile_conversation())

    # 3. Premium (includes receipt MessageHandler + admin approve/decline)
    for h in premium_handlers():
        app.add_handler(h)

    # 4. Main menu
    app.add_handler(menu_handler())

    # 5. Matching
    for h in matching_handlers():
        app.add_handler(h)

    # 5a. AI partner + topic cards, weekly stats
    for h in ai_handlers():
        app.add_handler(h)
    for h in stats_handlers():
        app.add_handler(h)

    # 5b. Swipe / discovery feature
    for h in swipe_handlers():
        app.add_handler(h)

    # 6. In-chat controls + message relay (relay is last inside this list)
    for h in chat_handlers():
        app.add_handler(h)

    # 7. Settings
    for h in settings_handlers():
        app.add_handler(h)

    # Admin broadcast: /send — announces the swipe feature to all users
    for h in broadcast_handlers():
        app.add_handler(h)

    # 8. Admin
    app.add_handler(admin_handler())

    # 9. Convenience shortcuts
    app.add_handler(CommandHandler("menu",    _show_menu))
    app.add_handler(CommandHandler("profile", _show_profile))
    app.add_handler(CommandHandler("premium", _show_premium))
    for h in referral_handlers():
        app.add_handler(h)

    # Background job: retry unmatched queue entries every N seconds
    app.job_queue.run_repeating(
        queue_matchmaking_tick,
        interval=WAITING_QUEUE_POLL_SECONDS,
        first=WAITING_QUEUE_POLL_SECONDS,
    )
    # Weekly stats card: Sundays 19:00 Tashkent
    app.job_queue.run_daily(weekly_stats_job, time=WEEKLY_SEND_TIME, days=WEEKLY_SEND_DAYS)

    # Background job: expire lapsed Premium, refresh banned cache, close idle AI chats
    app.job_queue.run_repeating(
        _maintenance_tick,
        interval=config.MAINTENANCE_INTERVAL_SECONDS,
        first=10,
    )

    logger.info("LingoMatch bot starting — long polling...")
    app.run_polling(drop_pending_updates=True)


async def _show_menu(update, context):
    from bot import db
    user = await db.get_user_by_telegram_id_async(update.effective_user.id)
    if user:
        lang = user.get("ui_language", "en")
        from bot.handlers.subscribe import ensure_subscribed
        if not await ensure_subscribed(update, context, lang):
            return
        from bot.handlers.menu import show_main_menu
        await show_main_menu(update, context, lang)


async def _show_profile(update, context):
    from bot import db
    user = await db.get_user_by_telegram_id_async(update.effective_user.id)
    lang = user.get("ui_language", "en") if user else "en"
    from bot.handlers.subscribe import ensure_subscribed
    if not await ensure_subscribed(update, context, lang):
        return
    from bot.handlers.profile import show_profile
    await show_profile(update, context)


async def _show_premium(update, context):
    from bot import db
    user = await db.get_user_by_telegram_id_async(update.effective_user.id)
    lang = user.get("ui_language", "en") if user else "en"
    from bot.handlers.subscribe import ensure_subscribed
    if not await ensure_subscribed(update, context, lang):
        return
    from bot.handlers.premium import show_premium
    await show_premium(update, context)


if __name__ == "__main__":
    main()